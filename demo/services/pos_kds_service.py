"""PosKdsService (Tầng Application Service — SCR-02 POS & SCR-03 KDS).

Điều phối UC-01..UC-05, UC-04/UC-05:
- Định giá theo Domain (SIZE_SURCHARGE, VAT_RATE)
- Kiểm tra tồn kho qua IInventoryService (DIP)
- Giao dịch ghi nguyên tử BEGIN IMMEDIATE + bắt lỗi Trigger ERR_SHIFT_CLOSED / IntegrityError
- Xử lý an toàn thanh toán VietQR PENDING khi sửa đơn, hủy đơn hoặc gộp bàn (MERGE)
- Phát thông báo qua INotificationService CHỈ SAU KHI COMMIT.
"""
from __future__ import annotations

import json
import sqlite3
from typing import Any, Dict, List, Optional

from demo.domain.models import (
    KDS_TRANSITIONS,
    SIZE_SURCHARGE,
    VAT_RATE,
    DomainError,
    OrderItemDTO,
    calculate_lines_subtotal,
    calculate_order_final_amount,
    calculate_unit_price,
)
from demo.repositories.pos_kds_repo import PosKdsRepository, RepoError
from demo.services.interfaces import IInventoryService, INotificationService


def _norm_pct(val: Any) -> str:
    if val is None or str(val).strip() == "":
        return "100%"
    s = str(val).strip()
    return s if s.endswith("%") else f"{s}%"


class PosKdsService:
    def __init__(
        self,
        conn: sqlite3.Connection,
        repo: PosKdsRepository,
        inventory_svc: IInventoryService,
        notification_svc: INotificationService,
    ):
        self.conn = conn
        self.repo = repo
        self.inventory_svc = inventory_svc
        self.notification_svc = notification_svc

    def _begin_immediate(self) -> None:
        if self.conn.in_transaction:
            self.conn.commit()
        try:
            self.conn.execute("BEGIN IMMEDIATE")
        except sqlite3.OperationalError as exc:
            if getattr(exc, "sqlite_errorcode", 0) & 255 in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise DomainError("DATABASE_BUSY", 503) from exc
            raise

    def _safe_rollback(self) -> None:
        if self.conn.in_transaction:
            self.conn.rollback()

    def _map_sqlite_error(self, exc: sqlite3.Error) -> DomainError:
        msg = str(exc)
        if "ERR_SHIFT_CLOSED" in msg:
            return DomainError("SHIFT_CLOSED", 409, detail="Không thể cập nhật đơn hàng thuộc ca đã CLOSED.")
        if isinstance(exc, sqlite3.IntegrityError):
            return DomainError("INVALID_REFERENCE_OR_CONSTRAINT", 422, detail=msg)
        return DomainError("DATABASE_ERROR", 409, detail=msg)

    def _to_dtos(self, lines: List[Dict[str, Any]]) -> List[OrderItemDTO]:
        return [
            OrderItemDTO(
                product_id=l["product_id"],
                size_code=l["size_code"],
                quantity=l["quantity"],
                toppings=[t["product_id"] for t in l["toppings"]],
            )
            for l in lines
        ]

    def _check_availability(self, lines: List[Dict[str, Any]]) -> Dict[str, Any]:
        r = self.inventory_svc.checkAvailability(self._to_dtos(lines))
        missing = getattr(r, "missing_items", None)
        if missing is None:
            missing = getattr(r, "missing", [])
        ok = getattr(r, "is_available", True)
        return {
            "is_available": bool(ok),
            "missing": [m if isinstance(m, (str, int, dict)) else vars(m) for m in missing],
        }

    def _price_items(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not items:
            raise DomainError("EMPTY_ORDER", 422)
        ids = {int(i["product_id"]) for i in items}
        for i in items:
            ids.update(int(t["product_id"]) for t in i.get("toppings", []))
        if not ids:
            raise DomainError("EMPTY_ORDER", 422)

        prods = self.repo.get_products_by_ids(list(ids))
        lines: List[Dict[str, Any]] = []
        for i in items:
            pid = int(i["product_id"])
            qty = int(i.get("quantity", 1))
            size = i.get("size_code", "S")
            p = prods.get(pid)
            if p is None or not p["is_active"] or p["is_topping"]:
                raise DomainError("PRODUCT_NOT_FOUND", 422, product_id=pid)
            if not p["is_available"]:
                raise DomainError("PRODUCT_UNAVAILABLE", 409, product_id=pid, name=p["name"])
            if qty <= 0 or size not in SIZE_SURCHARGE:
                raise DomainError("INVALID_ITEM", 422, product_id=pid)
            tops = []
            for t in i.get("toppings", []):
                tid = int(t["product_id"])
                tp = prods.get(tid)
                if tp is None or not tp["is_topping"] or not tp["is_active"]:
                    raise DomainError("TOPPING_NOT_FOUND", 422, product_id=tid)
                if not tp["is_available"]:
                    raise DomainError("PRODUCT_UNAVAILABLE", 409, product_id=tp["product_id"], name=tp["name"])
                tops.append({"product_id": tp["product_id"], "unit_price": tp["base_price"]})
            lines.append(
                {
                    "product_id": pid,
                    "quantity": qty,
                    "size_code": size,
                    "sugar_level": _norm_pct(i.get("sugar_level")),
                    "ice_level": _norm_pct(i.get("ice_level")),
                    "note": i.get("note"),
                    "unit_price": calculate_unit_price(p["base_price"], size),
                    "toppings": tops,
                }
            )
        return lines

    def _summary(self, o: Dict[str, Any], availability: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "order_id": o["order_id"],
            "version": o["version"],
            "order_code": o["order_code"],
            "status": o["status"],
            "payment_status": o["payment_status"],
            "subtotal_amount": o["subtotal_amount"],
            "final_amount": o["final_amount"],
            "table_id": o["table_id"],
            "table_code": o.get("table_code"),
            "items": o["items"],
            "availability": availability,
        }

    # ---------- Read queries ----------
    def list_tables(self) -> List[Dict[str, Any]]:
        tables = self.repo.list_tables_raw()
        open_orders = self.repo.list_open_orders_for_tables()
        by_table: Dict[int, List[Dict[str, Any]]] = {}
        for o in open_orders:
            by_table.setdefault(o["table_id"], []).append(o)
        for t in tables:
            t["open_orders"] = by_table.get(t["table_id"], [])
        return tables

    def get_menu(self) -> Dict[str, Any]:
        cats = self.repo.list_active_categories()
        prods = self.repo.list_active_products()
        rec_sizes = self.repo.list_recipe_sizes()
        size_order = {"S": 0, "M": 1, "L": 2, "STD": 3}
        by_prod: Dict[int, List[str]] = {}
        for r in rec_sizes:
            by_prod.setdefault(int(r["product_id"]), []).append(r["size_code"])
        for p in prods:
            sz = sorted(by_prod.get(int(p["product_id"]), []), key=lambda x: size_order.get(x, 9))
            p["sizes"] = sz
            p["is_available"] = p["is_available"] and ("STD" in sz if p["is_topping"] else bool(sz))
        return {
            "categories": cats,
            "products": [p for p in prods if not p["is_topping"]],
            "toppings": [p for p in prods if p["is_topping"]],
            "size_surcharge": SIZE_SURCHARGE,
        }

    def get_order(self, order_id: int) -> Dict[str, Any]:
        o = self.repo.get_order(order_id)
        if not o:
            raise DomainError("ORDER_NOT_FOUND", 404)
        return o

    # ---------- Write POS operations (BEGIN IMMEDIATE + Error mapping) ----------
    def create_order(
        self,
        employee_id: int,
        customer_id: int,
        order_type: str,
        table_id: Optional[int],
        items: List[Dict[str, Any]],
        request_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        request_body = json.dumps([customer_id, order_type, table_id, items], sort_keys=True)
        self._begin_immediate()
        try:
            if request_id:
                saved = self.repo.get_order_request(employee_id, request_id)
                if saved:
                    if saved["request_body"] != request_body:
                        raise DomainError("ORDER_REQUEST_CONFLICT", 409)
                    self.conn.commit()
                    return json.loads(saved["response_body"])
            lines = self._price_items(items)
            av = self._check_availability(lines)
            if not av["is_available"]:
                raise DomainError("INSUFFICIENT_STOCK", 409, availability=av)
            shift_id = self.repo.open_shift_id()
            if shift_id is None:
                raise DomainError("NO_OPEN_SHIFT", 409, detail="Chưa có ca làm việc nào đang mở.")

            resolved_table_id = table_id
            if order_type == "DINE_IN":
                t = self.repo.get_table(table_id) if table_id else None
                if t is None:
                    raise DomainError("TABLE_REQUIRED", 422, detail="Đơn tại bàn phải chọn bàn hợp lệ.")
            else:
                resolved_table_id = None

            order_id = self.repo.insert_order(
                shift_id=shift_id,
                employee_id=employee_id,
                customer_id=customer_id,
                table_id=resolved_table_id,
                order_type=order_type,
                vat_rate=VAT_RATE,
            )
            self.repo.insert_order_items(order_id, lines)
            subtotal = calculate_lines_subtotal(lines)
            final_amount = calculate_order_final_amount(subtotal, 0.0, VAT_RATE)
            self.repo.update_order_totals(order_id, subtotal, VAT_RATE, final_amount, reset_promo=False)
            self.repo.set_table_status(resolved_table_id, "OCCUPIED")
            result = self._summary(self.repo.get_order(order_id), av)
            if request_id:
                self.repo.insert_order_request(employee_id, request_id, request_body, json.dumps(result))
            self.conn.commit()
            return result
        except DomainError:
            self._safe_rollback()
            raise
        except RepoError as exc:
            self._safe_rollback()
            raise DomainError(exc.code, exc.status, **exc.extra)
        except sqlite3.Error as exc:
            self._safe_rollback()
            raise self._map_sqlite_error(exc)
        except Exception:
            self._safe_rollback()
            raise

    def update_order_items(
        self,
        order_id: int,
        items: List[Dict[str, Any]],
        version: int,
        customer_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        self._begin_immediate()
        try:
            o = self.repo.get_order(order_id)
            if not o:
                raise DomainError("ORDER_NOT_FOUND", 404)
            if o["status"] != "NEW" or o["payment_status"] != "UNPAID":
                raise DomainError("ORDER_NOT_EDITABLE", 409)
            if o.get("shift_status") != "OPEN":
                raise DomainError("SHIFT_CLOSED", 409, detail="Không thể sửa đơn thuộc ca đã CLOSED.")

            if o["version"] != version:
                raise DomainError("ORDER_VERSION_CONFLICT", 409, detail="Đơn đã được thay đổi. Tải lại đơn trước khi lưu.")

            lines = self._price_items(items)
            av = self._check_availability(lines)
            if not av["is_available"]:
                raise DomainError("INSUFFICIENT_STOCK", 409, availability=av)

            # Hủy các mã QR PENDING cũ và xóa preview khuyến mãi/điểm vì giỏ hàng đã thay đổi
            self.repo.invalidate_pending_payments(order_id)
            self.repo.delete_order_items(order_id)
            self.repo.insert_order_items(order_id, lines)
            subtotal = calculate_lines_subtotal(lines)
            final_amount = calculate_order_final_amount(subtotal, 0.0, VAT_RATE)
            self.repo.update_order_totals(order_id, subtotal, VAT_RATE, final_amount, reset_promo=True)
            if customer_id is not None:
                self.repo.update_order_customer(order_id, customer_id)
            result = self._summary(self.repo.get_order(order_id), av)
            self.conn.commit()
            return result
        except DomainError:
            self._safe_rollback()
            raise
        except sqlite3.Error as exc:
            self._safe_rollback()
            raise self._map_sqlite_error(exc)
        except Exception:
            self._safe_rollback()
            raise

    def cancel_order(self, order_id: int, reason: str) -> Dict[str, Any]:
        clean_reason = (reason or "").strip()
        if not clean_reason:
            raise DomainError("CANCEL_REASON_REQUIRED", 422)

        self._begin_immediate()
        try:
            o = self.repo.get_order(order_id)
            if not o:
                raise DomainError("ORDER_NOT_FOUND", 404)
            if o["payment_status"] != "UNPAID" or o["status"] != "NEW":
                raise DomainError("ORDER_NOT_CANCELLABLE", 409)
            if o.get("shift_status") != "OPEN":
                raise DomainError("SHIFT_CLOSED", 409, detail="Không thể hủy đơn thuộc ca đã CLOSED.")

            self.repo.invalidate_pending_payments(order_id)
            if self.repo.mark_order_cancelled(order_id, clean_reason) != 1:
                raise DomainError("ORDER_NOT_CANCELLABLE", 409)
            self.repo.release_table_if_idle(o["table_id"], exclude_order=order_id)
            self.conn.commit()
            updated = self.repo.get_order(order_id)
            return {
                "order_id": updated["order_id"],
                "status": updated["status"],
                "void_reason": updated["void_reason"],
            }
        except DomainError:
            self._safe_rollback()
            raise
        except sqlite3.Error as exc:
            self._safe_rollback()
            raise self._map_sqlite_error(exc)
        except Exception:
            self._safe_rollback()
            raise

    def transfer_tables(self, source_id: int, target_id: int, mode: str) -> Dict[str, Any]:
        if source_id == target_id or mode not in ("MOVE", "MERGE"):
            raise DomainError("INVALID_TRANSFER", 422)

        self._begin_immediate()
        try:
            src = self.repo.get_table(source_id)
            dst = self.repo.get_table(target_id)
            if not src or not dst:
                raise DomainError("TABLE_NOT_FOUND", 404)
            src_orders = self.repo.get_open_orders_on_table(source_id)
            if not src_orders:
                raise DomainError("SOURCE_TABLE_EMPTY", 409)

            if mode == "MOVE":
                if dst["status"] != "AVAILABLE":
                    raise DomainError("TARGET_TABLE_OCCUPIED", 409)
                self.repo.move_orders_table(source_id, target_id)
            else:
                dst_order = self.repo.get_draft_order_on_table(target_id)
                drafts = [o for o in src_orders if o["status"] == "NEW" and o["payment_status"] == "UNPAID"]
                if not dst_order or len(drafts) != len(src_orders):
                    raise DomainError("MERGE_REQUIRES_DRAFT_ORDERS", 409)

                involved_ids = [o["order_id"] for o in drafts] + [dst_order["order_id"]]
                if self.repo.count_pending_payments_for_orders(involved_ids) > 0:
                    raise DomainError(
                        "PENDING_VIETQR_EXISTS",
                        409,
                        detail="Đang có mã VietQR chờ thanh toán trên bàn cần gộp. Vui lòng hoàn tất hoặc sửa đơn để hủy QR trước khi gộp bàn.",
                    )

                for o in drafts:
                    oid = int(o["order_id"])
                    if self.repo.count_non_failed_payments_for_order(oid) > 0:
                        raise DomainError("ORDER_HAS_PAYMENT_RECORDS", 409)
                    self.repo.move_order_items(oid, int(dst_order["order_id"]))
                    self.repo.delete_failed_payments_for_order(oid)
                    self.repo.delete_order_by_id(oid)

                sub = self.repo.sum_order_items_subtotal(int(dst_order["order_id"]))
                final_amount = calculate_order_final_amount(sub, 0.0, VAT_RATE)
                self.repo.update_order_totals(
                    int(dst_order["order_id"]), sub, VAT_RATE, final_amount, reset_promo=True
                )

            self.repo.set_table_status(source_id, "AVAILABLE")
            self.repo.set_table_status(target_id, "OCCUPIED")
            self.conn.commit()
            return {"source_table_id": source_id, "target_table_id": target_id, "mode": mode}
        except DomainError:
            self._safe_rollback()
            raise
        except sqlite3.Error as exc:
            self._safe_rollback()
            raise self._map_sqlite_error(exc)
        except Exception:
            self._safe_rollback()
            raise

    # ---------- KDS & Notifications ----------
    def get_kds_queue(self) -> List[Dict[str, Any]]:
        return self.repo.kds_queue()

    def update_kds_status(self, order_id: int, new_status: str) -> Dict[str, Any]:
        self._begin_immediate()
        try:
            o = self.repo.get_order_status_row(order_id)
            if not o:
                raise DomainError("ORDER_NOT_FOUND", 404)
            if o["payment_status"] != "PAID":
                raise DomainError("ORDER_NOT_PAID", 409)
            if KDS_TRANSITIONS.get(o["status"]) != new_status:
                raise DomainError("INVALID_TRANSITION", 409, current=o["status"], requested=new_status)

            updated = self.repo.update_order_status_raw(order_id, o["status"], new_status)
            if updated == 0:
                raise DomainError("INVALID_TRANSITION", 409, current="CHANGED", requested=new_status)
            if new_status == "SERVED":
                self.repo.release_table_if_idle(o["table_id"], exclude_order=order_id)
            table_code = self.repo.get_table_code_for_order(order_id)
            self.conn.commit()
        except DomainError:
            self._safe_rollback()
            raise
        except sqlite3.Error as exc:
            self._safe_rollback()
            raise self._map_sqlite_error(exc)
        except Exception:
            self._safe_rollback()
            raise

        # Chỉ phát sự kiện sau khi COMMIT
        if new_status == "READY":
            try:
                self.notification_svc.notifyOrderReady(order_id, table_code or "Mang về")
            except Exception:
                pass
        return {"order_id": order_id, "status": new_status, "table_code": table_code}

    def set_product_availability(self, product_id: int, is_available: bool) -> Dict[str, Any]:
        self._begin_immediate()
        try:
            rows = self.repo.set_product_availability(product_id, is_available)
            if rows == 0:
                raise DomainError("PRODUCT_NOT_FOUND", 404)
            self.conn.commit()
            return {"product_id": product_id, "is_available": bool(is_available)}
        except DomainError:
            self._safe_rollback()
            raise
        except Exception:
            self._safe_rollback()
            raise

    def get_notifications_feed(self, role: str, since: int = 0) -> Dict[str, Any]:
        return self.notification_svc.feed(role, since)
