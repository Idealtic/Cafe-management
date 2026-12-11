"""NotificationSubsystem (Chi — Phân hệ M2).

Pattern Observer (xem models/06_Class_Patterns/pattern_observer):
    Subject  = OrderEventSubject
    Observer = IOrderObserver  ->  BaristaKDSObserver, CashierReadyObserver, ManagerStockObserver
Giao diện ra ngoài là INotificationService (Lesson11 Slide 8): mọi caller đi qua
NotificationSubsystemProxy, các Observer/Subject chỉ là chi tiết nội bộ.

Quy tắc: chỉ gọi các hàm notify*/alert* SAU KHI transaction đã COMMIT.
"""
from __future__ import annotations

import threading
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Deque, Dict, List, Optional

from demo.services.interfaces import INotificationService


class OrderEventType(str, Enum):
    NEW_PAID_ORDER = "NEW_PAID_ORDER"
    ORDER_READY = "ORDER_READY"
    LOW_STOCK = "LOW_STOCK"


@dataclass
class OrderEvent:
    event_type: OrderEventType
    order_id: Optional[int] = None
    table_code: Optional[str] = None
    items: List[Any] = field(default_factory=list)
    alerts: List[Any] = field(default_factory=list)
    event_id: int = 0
    created_at: str = ""

    def to_dict(self) -> Dict[str, Any]:
        def plain(x: Any) -> Any:
            if hasattr(x, "__dict__"):
                return {k: plain(v) for k, v in vars(x).items()}
            if isinstance(x, (list, tuple)):
                return [plain(i) for i in x]
            return x
        return {
            "event_id": self.event_id,
            "event_type": self.event_type.value,
            "order_id": self.order_id,
            "table_code": self.table_code,
            "items": plain(self.items),
            "alerts": plain(self.alerts),
            "created_at": self.created_at,
        }


class IOrderObserver(ABC):
    @abstractmethod
    def update(self, event: OrderEvent) -> None: ...


class OrderEventSubject:
    """Subject: giữ danh sách observer, đánh số sự kiện và phát tới tất cả."""

    def __init__(self) -> None:
        self._observers: List[IOrderObserver] = []
        self._lock = threading.Lock()
        self._seq = 0

    def attach(self, observer: IOrderObserver) -> None:
        with self._lock:
            if observer not in self._observers:
                self._observers.append(observer)

    def detach(self, observer: IOrderObserver) -> None:
        with self._lock:
            if observer in self._observers:
                self._observers.remove(observer)

    def notify(self, event: OrderEvent) -> None:
        with self._lock:
            self._seq += 1
            event.event_id = self._seq
            event.created_at = datetime.now().isoformat(timespec="seconds")
            targets = list(self._observers)
        for obs in targets:  # một observer lỗi không được làm hỏng luồng thanh toán
            try:
                obs.update(event)
            except Exception:  # pragma: no cover
                pass


class _BufferedObserver(IOrderObserver):
    accepts: OrderEventType
    maxlen = 200

    def __init__(self) -> None:
        self._buf: Deque[OrderEvent] = deque(maxlen=self.maxlen)
        self._lock = threading.Lock()

    def update(self, event: OrderEvent) -> None:
        if event.event_type == self.accepts:
            with self._lock:
                self._buf.append(event)

    def since(self, last_id: int = 0) -> List[OrderEvent]:
        with self._lock:
            return [e for e in self._buf if e.event_id > last_id]


class BaristaKDSObserver(_BufferedObserver):
    """UC-04: nhận phiếu đơn mới đã PAID để KDS làm nổi bật / báo âm."""
    accepts = OrderEventType.NEW_PAID_ORDER

    def pendingTickets(self, last_id: int = 0) -> List[OrderEvent]:
        return self.since(last_id)


class CashierReadyObserver(_BufferedObserver):
    """Thu ngân thấy đơn READY để gọi khách / phục vụ."""
    accepts = OrderEventType.ORDER_READY

    def popReadyOrders(self, last_id: int = 0) -> List[OrderEvent]:
        return self.since(last_id)


class ManagerStockObserver(IOrderObserver):
    """UC-10: giữ danh sách cảnh báo tồn thấp mới nhất cho Manager."""

    def __init__(self) -> None:
        self._alerts: List[Any] = []
        self._last: Optional[OrderEvent] = None
        self._lock = threading.Lock()

    def update(self, event: OrderEvent) -> None:
        if event.event_type == OrderEventType.LOW_STOCK:
            with self._lock:
                self._alerts = list(event.alerts)
                self._last = event

    def currentAlerts(self) -> List[Any]:
        with self._lock:
            return list(self._alerts)


class NotificationSubsystemProxy(INotificationService):
    """<<subsystem proxy>> — cổng duy nhất vào NotificationSubsystem."""

    def __init__(self, subject: Optional[OrderEventSubject] = None) -> None:
        self._subject = subject or OrderEventSubject()
        self.barista = BaristaKDSObserver()
        self.cashier = CashierReadyObserver()
        self.manager = ManagerStockObserver()
        for obs in (self.barista, self.cashier, self.manager):
            self._subject.attach(obs)

    # ---- INotificationService (chữ ký đóng băng) ----
    def notifyBaristaNewOrder(self, orderId: int, tableCode: str, items: List[Any]) -> None:
        self._subject.notify(OrderEvent(OrderEventType.NEW_PAID_ORDER, orderId, tableCode, list(items)))

    def notifyOrderReady(self, orderId: int, tableCode: str) -> None:
        self._subject.notify(OrderEvent(OrderEventType.ORDER_READY, orderId, tableCode))

    def alertLowStock(self, alerts: List[Any]) -> None:
        if alerts:
            self._subject.notify(OrderEvent(OrderEventType.LOW_STOCK, alerts=list(alerts)))

    # ---- đọc feed cho giao diện (HTTP polling) ----
    def feed(self, role: str, since: int = 0) -> Dict[str, Any]:
        out: Dict[str, Any] = {"events": []}
        if role in ("BARISTA", "MANAGER"):
            out["events"] += [e.to_dict() for e in self.barista.pendingTickets(since)]
        if role in ("CASHIER", "MANAGER"):
            out["events"] += [e.to_dict() for e in self.cashier.popReadyOrders(since)]
        if role == "MANAGER":
            out["low_stock"] = [
                vars(a) if hasattr(a, "__dict__") else a for a in self.manager.currentAlerts()
            ]
        out["events"].sort(key=lambda e: e["event_id"])
        out["last_id"] = max([since] + [e["event_id"] for e in out["events"]])
        return out


_default: Optional[NotificationSubsystemProxy] = None
_default_lock = threading.Lock()


def get_notification_service() -> NotificationSubsystemProxy:
    """Singleton theo tiến trình (observer giữ trạng thái trong bộ nhớ).
    `demo/dependencies.py` nên re-export hàm này làm provider của INotificationService."""
    global _default
    with _default_lock:
        if _default is None:
            _default = NotificationSubsystemProxy()
        return _default
