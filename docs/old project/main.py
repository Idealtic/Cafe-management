import os
from managers import CustomerManager, ProductManager, BillManager
from models import Customer, Product, Bill, BillDetail
from utils import load_customer, load_products, load_bill, save_customers, save_product, save_bills, get_string_input, get_int_input, get_float_input, get_date_input

def customer_menu(manager: CustomerManager):
    cancel_msg = "--- [Hệ thống: Nhập -1 ở bất kỳ bước nào để hủy thao tác] ---"
    while True:
        print("\n--- QUẢN LÝ KHÁCH HÀNG ---")
        print("1. Thêm khách hàng")
        print("2. Xem danh sách khách hàng")
        print("3. Sửa thông tin khách hàng")
        print("4. Xóa khách hàng")
        print("5. Tìm kiếm khách hàng theo tên")
        print("0. Quay lại")
        choice = get_int_input("Chọn chức năng: ")

        if choice == 1:
            print(cancel_msg)
            cid = get_string_input("Nhập mã KH: ", allow_empty=False)
            if cid == '-1': continue
            if manager.find_customer(cid):
                print("Lỗi: Mã khách hàng đã tồn tại!")
                continue
            name = get_string_input("Nhập tên KH: ")
            if name == '-1': continue
            phone = get_string_input("Nhập số điện thoại: ")
            if phone == '-1': continue
            gender = get_int_input("Nhập giới tính (0=Nam, 1=Nữ, 2=Khác): ", True, min_val=0, max_val=2)
            if gender is None: continue
            ctype = get_int_input("Nhập loại KH (0=Vãng lai, 1=Đăng ký): ", True, min_val=0, max_val=1)
            if ctype is None: continue
            if manager.add_customer(Customer(cid, name, phone, gender, ctype)):
                print("Thêm thành công!")
        elif choice == 2:
            print(f"{'Mã KH':<10} | {'Tên':<20} | {'SĐT':<15} | {'Giới tính':<10} | {'Loại'}")
            print("-" * 70)
            for c in manager.get_all():
                g_str = "Nam" if c.gender == 0 else ("Nữ" if c.gender == 1 else "Khác")
                t_str = "Đăng ký" if c.customer_type == 1 else "Vãng lai"
                print(f"{c.customer_id:<10} | {c.name:<20} | {c.phone:<15} | {g_str:<10} | {t_str}")
        elif choice == 3:
            print(cancel_msg)
            cid = get_string_input("Nhập mã KH cần sửa: ", allow_empty=False)
            if cid == '-1': continue
            if not manager.find_customer(cid):
                print("Lỗi: Không tìm thấy khách hàng.")
            else:
                name = get_string_input("Nhập tên KH mới: ")
                if name == '-1': continue
                phone = get_string_input("Nhập số điện thoại mới: ")
                if phone == '-1': continue
                gender = get_int_input("Nhập giới tính mới (0=Nam, 1=Nữ, 2=Khác): ", True, min_val=0, max_val=2)
                if gender is None: continue
                ctype = get_int_input("Nhập loại KH mới (0=Vãng lai, 1=Đăng ký): ", True, min_val=0, max_val=1)
                if ctype is None: continue
                manager.update_customer(cid, name, phone, gender, ctype)
                print("Cập nhật thành công!")
        elif choice == 4:
            print(cancel_msg)
            cid = get_string_input("Nhập mã KH cần xóa: ", allow_empty=False)
            if cid == '-1': continue
            if manager.delete_customer(cid):
                print("Xóa thành công!")
            else:
                print("Lỗi: Không tìm thấy khách hàng.")
        elif choice == 5:
            print(cancel_msg)
            name = get_string_input("Nhập tên KH cần tìm: ")
            if name == '-1': continue
            results = manager.find_customers_by_name(name)
            if results.size == 0:
                print("Không tìm thấy kết quả nào.")
            else:
                print(f"{'Mã KH':<10} | {'Tên':<20} | {'SĐT':<15} | {'Giới tính':<10} | {'Loại'}")
                print("-" * 70)
                for c in results:
                    g_str = "Nam" if c.gender == 0 else ("Nữ" if c.gender == 1 else "Khác")
                    t_str = "Đăng ký" if c.customer_type == 1 else "Vãng lai"
                    print(f"{c.customer_id:<10} | {c.name:<20} | {c.phone:<15} | {g_str:<10} | {t_str}")
        elif choice == 0:
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn lại.")

def product_menu(manager: ProductManager):
    cancel_msg = "--- [Hệ thống: Nhập -1 ở bất kỳ bước nào để hủy thao tác] ---"
    while True:
        print("\n--- QUẢN LÝ SẢN PHẨM ---")
        print("1. Thêm sản phẩm")
        print("2. Xem danh sách sản phẩm")
        print("3. Sửa thông tin sản phẩm")
        print("4. Xóa sản phẩm")
        print("5. Tìm kiếm sản phẩm theo tên")
        print("0. Quay lại")
        choice = get_int_input("Chọn chức năng: ")

        if choice == 1:
            print(cancel_msg)
            pid = get_string_input("Nhập mã SP: ", allow_empty=False)
            if pid == '-1': continue
            if manager.find_product(pid):
                print("Lỗi: Mã sản phẩm đã tồn tại!")
                continue
            name = get_string_input("Nhập tên SP: ")
            if name == '-1': continue
            price = get_float_input("Nhập giá tiền: ", True, min_val=0.0)
            if price is None: continue
            unit = get_string_input("Nhập đơn vị tính: ")
            if unit == '-1': continue
            category = get_string_input("Nhập loại SP: ")
            if category == '-1': continue
            min_q = get_int_input("Nhập số lượng tối thiểu để CK: ", True, min_val=0)
            if min_q is None: continue
            discount = get_float_input("Nhập phần trăm CK (0.0 - 1.0): ", True, min_val=0.0, max_val=1.0)
            if discount is None: continue
            if manager.add_product(Product(pid, name, price, unit, category, min_q, discount)):
                print("Thêm thành công!")
        elif choice == 2:
            print(f"{'Mã SP':<10} | {'Tên SP':<20} | {'Giá':<10} | {'Đơn vị':<10} | {'Loại':<15} | {'Min SL':<10} | {'CK'}")
            print("-" * 95)
            for p in manager.get_all():
                print(f"{p.product_id:<10} | {p.name:<20} | {float(p.price):<10.2f} | {p.unit:<10} | {p.category:<15} | {p.min_quantity:<10} | {p.discount_rate}")
        elif choice == 3:
            print(cancel_msg)
            pid = get_string_input("Nhập mã SP cần sửa: ", allow_empty=False)
            if pid == '-1': continue
            if not manager.find_product(pid):
                print("Lỗi: Không tìm thấy sản phẩm.")
            else:
                name = get_string_input("Nhập tên SP mới: ")
                if name == '-1': continue
                price = get_float_input("Nhập giá tiền mới: ", True, min_val=0.0)
                if price is None: continue
                unit = get_string_input("Nhập đơn vị tính mới: ")
                if unit == '-1': continue
                category = get_string_input("Nhập loại SP mới: ")
                if category == '-1': continue
                min_q = get_int_input("Nhập số lượng tối thiểu CK mới: ", True, min_val=0)
                if min_q is None: continue
                discount = get_float_input("Nhập phần trăm CK mới: ", True, min_val=0.0, max_val=1.0)
                if discount is None: continue
                manager.update_product(pid, name, price, unit, category, min_q, discount)
                print("Cập nhật thành công!")
        elif choice == 4:
            print(cancel_msg)
            pid = get_string_input("Nhập mã SP cần xóa: ", allow_empty=False)
            if pid == '-1': continue
            if manager.delete_product(pid):
                print("Xóa thành công!")
            else:
                print("Lỗi: Không tìm thấy sản phẩm.")
        elif choice == 5:
            print(cancel_msg)
            name = get_string_input("Nhập tên SP cần tìm: ")
            if name == '-1': continue
            results = manager.find_products_by_name(name)
            if results.size == 0:
                print("Không tìm thấy kết quả nào.")
            else:
                print(f"{'Mã SP':<10} | {'Tên SP':<20} | {'Giá':<10} | {'Đơn vị':<10} | {'Loại':<15} | {'Min SL':<10} | {'CK'}")
                print("-" * 95)
                for p in results:
                    print(f"{p.product_id:<10} | {p.name:<20} | {float(p.price):<10.2f} | {p.unit:<10} | {p.category:<15} | {p.min_quantity:<10} | {p.discount_rate}")
        elif choice == 0:
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn lại.")

def bill_menu(bill_manager: BillManager, cust_manager: CustomerManager, prod_manager: ProductManager):
    cancel_msg = "--- [Hệ thống: Nhập -1 ở bất kỳ bước nào để hủy thao tác] ---"
    while True:
        print("\n--- QUẢN LÝ HÓA ĐƠN ---")
        print("1. Lập hóa đơn mới")
        print("2. Xem danh sách hóa đơn")
        print("3. Xem chi tiết một hóa đơn")
        print("4. Cập nhật ngày hóa đơn")
        print("5. Xóa hóa đơn")
        print("0. Quay lại")
        choice = get_int_input("Chọn chức năng: ")

        if choice == 1:
            print(cancel_msg)
            inv_id = get_string_input("Nhập mã hóa đơn mới: ", allow_empty=False)
            if inv_id == '-1': continue
            if bill_manager.find_bill(inv_id):
                print("Lỗi: Mã hóa đơn đã tồn tại!")
                continue
                
            cust_id = get_string_input("Nhập mã khách hàng: ", allow_empty=False)
            if cust_id == '-1': continue
            if not cust_manager.find_customer(cust_id):
                print("Lỗi: Không tìm thấy khách hàng này! Hãy thêm khách hàng trước.")
                continue
                
            date = get_date_input("Nhập ngày lập hóa đơn (VD: 17/06/2026): ")
            if date == '-1': continue
            
            bill = bill_manager.add_bill(inv_id, cust_id, date, 0.1)
            if not bill:
                continue
                
            print("=> Tạo hóa đơn thành công! Bắt đầu thêm sản phẩm vào hóa đơn.")
            print(cancel_msg)
            while True:
                prod_id = get_string_input("Nhập mã sản phẩm: ", allow_empty=False)
                if prod_id == '-1':
                    break
                
                product = prod_manager.find_product(prod_id)
                if not product:
                    print("Lỗi: Không tìm thấy sản phẩm này!")
                    continue
                    
                qty = get_int_input("Nhập số lượng: ", True)
                if qty is None: continue
                if qty <= 0:
                    print("Số lượng phải lớn hơn 0!")
                    continue
                    
                discount_rate = 0.0
                if qty >= int(product.min_quantity):
                    discount_rate = float(product.discount_rate)
                    print(f"-> Đã áp dụng chiết khấu {discount_rate*100}% cho sản phẩm này!")
                    
                bill_manager.add_item_to_bill(inv_id, prod_id, qty, float(product.price), discount_rate)
                print(f"Đã thêm {qty} x {product.name} vào hóa đơn.")
                
            print("=> Đã hoàn thành lập hóa đơn!")

        elif choice == 2:
            print(f"{'Mã HĐ':<10} | {'Mã KH':<10} | {'Ngày lập':<15} | {'Tổng tiền (Sau VAT)'}")
            print("-" * 65)
            for b in bill_manager.get_all():
                print(f"{b.bill_id:<10} | {b.customer_id:<10} | {b.time_created:<15} | {b.final_amount:<10.2f}")

        elif choice == 3:
            print(cancel_msg)
            inv_id = get_string_input("Nhập mã hóa đơn cần xem: ", allow_empty=False)
            if inv_id == '-1': continue
            bill_manager.show_bill_full(inv_id)

        elif choice == 4:
            print(cancel_msg)
            inv_id = get_string_input("Nhập mã hóa đơn cần sửa ngày: ", allow_empty=False)
            if inv_id == '-1': continue
            if not bill_manager.find_bill(inv_id):
                print("Không tìm thấy hóa đơn!")
            else:
                new_date = get_date_input("Nhập ngày mới: ")
                if new_date == '-1': continue
                bill_manager.update_bill_date(inv_id, new_date)
                print("Cập nhật ngày thành công!")

        elif choice == 5:
            print(cancel_msg)
            inv_id = get_string_input("Nhập mã hóa đơn cần xóa: ", allow_empty=False)
            if inv_id == '-1': continue
            if not bill_manager.delete_bill(inv_id):
                print("Không tìm thấy hóa đơn!")

        elif choice == 0:
            break
        else:
            print("Lựa chọn không hợp lệ.")

def report_menu(bill_manager: BillManager, prod_manager: ProductManager):
    cancel_msg = "--- [Hệ thống: Nhập -1 ở bất kỳ bước nào để hủy thao tác] ---"
    while True:
        print("\n--- BÁO CÁO THỐNG KÊ ---")
        print("1. Thống kê doanh thu theo ngày")
        print("2. Thống kê doanh thu theo tháng")
        print("3. Top 10 sản phẩm bán chạy nhất theo ngày")
        print("4. Top 10 sản phẩm bán chạy nhất theo tháng")
        print("0. Quay lại")
        choice = get_int_input("Chọn chức năng: ")

        if choice == 1:
            print(cancel_msg)
            date_str = get_date_input("Nhập ngày cần thống kê (VD: 17/06/2026): ")
            if date_str == '-1': continue
            rev = bill_manager.get_revenue_by_date(date_str)
            print(f"Tổng doanh thu trong ngày {date_str} là: {rev:,.2f}")
        elif choice == 2:
            print(cancel_msg)
            month_str = get_date_input("Nhập tháng cần thống kê (VD: 06/2026): ", is_month_only=True)
            if month_str == '-1': continue
            rev = bill_manager.get_revenue_by_month(month_str)
            print(f"Tổng doanh thu trong tháng {month_str} là: {rev:,.2f}")
        elif choice == 3:
            print(cancel_msg)
            date_str = get_date_input("Nhập ngày cần thống kê (VD: 17/06/2026): ")
            if date_str == '-1': continue
            print(f"\n--- TOP SẢN PHẨM BÁN CHẠY NGÀY {date_str} ---")
            top_list = bill_manager.get_top_selling_products(10, date_filter=date_str)
            if top_list.size == 0:
                print("Chưa có dữ liệu bán hàng.")
            else:
                print(f"{'Mã SP':<10} | {'Tên Sản Phẩm':<20} | {'Số lượng đã bán'}")
                print("-" * 55)
                for item in top_list:
                    prod = prod_manager.find_product(item.product_id)
                    p_name = prod.name if prod else "N/A"
                    print(f"{item.product_id:<10} | {p_name:<20} | {item.quantity}")
        elif choice == 4:
            print(cancel_msg)
            month_str = get_date_input("Nhập tháng cần thống kê (VD: 06/2026): ", is_month_only=True)
            if month_str == '-1': continue
            print(f"\n--- TOP SẢN PHẨM BÁN CHẠY THÁNG {month_str} ---")
            top_list = bill_manager.get_top_selling_products(10, month_filter=month_str)
            if top_list.size == 0:
                print("Chưa có dữ liệu bán hàng.")
            else:
                print(f"{'Mã SP':<10} | {'Tên Sản Phẩm':<20} | {'Số lượng đã bán'}")
                print("-" * 55)
                for item in top_list:
                    prod = prod_manager.find_product(item.product_id)
                    p_name = prod.name if prod else "N/A"
                    print(f"{item.product_id:<10} | {p_name:<20} | {item.quantity}")
        elif choice == 0:
            break
        else:
            print("Lựa chọn không hợp lệ.")

def main():
    if not os.path.exists("data"):
        os.makedirs("data")

    # Load dữ liệu từ file khi khởi động
    customers_data = load_customer("data/customers.txt")
    products_data = load_products("data/products.txt")
    bills_data = load_bill("data/bills.txt")

    customer_manager = CustomerManager(customers_data)
    product_manager = ProductManager(products_data)
    bill_manager = BillManager(bills_data)

    while True:
        print("\n" + "="*40)
        print("   CHƯƠNG TRÌNH QUẢN LÝ BÁN HÀNG   ")
        print("="*40)
        print("1. Quản lý khách hàng")
        print("2. Quản lý sản phẩm")
        print("3. Quản lý hóa đơn")
        print("4. Báo cáo thống kê")
        print("0. Thoát và Lưu dữ liệu")
        print("="*40)
        
        choice = get_int_input("Chọn chức năng (0-4): ")
        
        if choice == 1:
            customer_menu(customer_manager)
        elif choice == 2:
            product_menu(product_manager)
        elif choice == 3:
            bill_menu(bill_manager, customer_manager, product_manager)
        elif choice == 4:
            report_menu(bill_manager, product_manager)
        elif choice == 0:
            # Lưu dữ liệu xuống file khi thoát
            save_customers("data/customers.txt", customer_manager.get_all())
            save_product("data/products.txt", product_manager.get_all())
            save_bills("data/bills.txt", bill_manager.get_all())
            print("=> Đã lưu dữ liệu thành công vào thư mục 'data/'!")
            print("Cảm ơn bạn đã sử dụng chương trình. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng thử lại.")

if __name__ == '__main__':
    main()