"""File quản lý các đối tượng"""
from models import Customer, Product, Bill, BillDetail
from data_structure import DoublyLinkedList

"""Quản lý hoá đơn và chi tiết hoá đơn"""
class BillManager:
    def __init__(self, initial_data=None):
        # initial_data là danh sách các hóa đơn (DoublyLinkedList) load từ file
        self.bills = initial_data if initial_data else DoublyLinkedList()
        # Tính toán lại tổng tiền cho các hóa đơn vừa được load từ file
        for b in self.bills:
            b.amount_before_vat = 0
            for d in b.details:
                # current_price là giá lúc mua, current_discount là chiết khấu lúc mua
                b.amount_before_vat += d.quantity * float(d.current_price) * (1 - float(d.current_discount))
            b.final_amount = b.amount_before_vat * (1 + float(b.vat))

    def add_bill(self, bill_id, customer_id, time_created, vat=0.1):
        self.bills.bubble_sort("bill_id")
        if self.bills.binary_search("bill_id", bill_id):
            print("Lỗi: ID hóa đơn đã tồn tại!")
            return None
        new_bill = Bill(bill_id, customer_id, time_created, vat)
        self.bills.append(new_bill)
        return new_bill

    def add_item_to_bill(self, bill_id, product_id, quantity, unit_price, discount_rate):
        self.bills.bubble_sort("bill_id")
        bill = self.bills.binary_search("bill_id", bill_id)
        if bill:
            new_detail = BillDetail(product_id, quantity, unit_price, discount_rate)
            bill.details.append(new_detail)
            
            subtotal = quantity * unit_price * (1 - discount_rate)
            bill.amount_before_vat += subtotal
            bill.final_amount = bill.amount_before_vat * (1 + float(bill.vat))

    def find_bill(self, bill_id):
        self.bills.bubble_sort("bill_id")
        return self.bills.binary_search("bill_id", bill_id)

    def update_bill_date(self, bill_id, new_date):
        bill = self.find_bill(bill_id)
        if bill:
            bill.time_created = new_date
            return True
        return False

    def delete_bill(self, bill_id):
        curr = self.bills.head
        idx = 0
        while curr:
            if curr.val.bill_id == bill_id:
                self.bills.remove_at(idx)
                print(f"Đã xóa hóa đơn {bill_id}")
                return True
            curr = curr.next
            idx += 1
        return False

    def show_bill_full(self, bill_id):
        bill = self.find_bill(bill_id)
        if not bill:
            print("Không tìm thấy hóa đơn!")
            return
        
        print(f"Hóa đơn ID: {bill.bill_id} | KH: {bill.customer_id} | Ngày: {bill.time_created} | Trước VAT: {bill.amount_before_vat:,.2f} | VAT: {float(bill.vat)*100}% | Sau VAT: {bill.final_amount:,.2f}")
        for d in bill.details:
            subtotal = d.quantity * float(d.current_price) * (1 - float(d.current_discount))
            print(f"  + SP ID: {d.product_id} | SL: {d.quantity} | Đơn giá: {float(d.current_price):,.2f} | CK: {float(d.current_discount)*100}% | Thành tiền: {subtotal:,.2f}")

    def get_all(self):
        return self.bills

    def get_revenue_by_date(self, date_string):
        revenue = 0
        for b in self.bills:
            if b.time_created == date_string and b.status == 1:
                revenue += b.final_amount
        return revenue

    def get_revenue_by_month(self, month_string):
        revenue = 0
        for b in self.bills:
            if b.time_created.endswith(month_string) and b.status == 1:
                revenue += b.final_amount
        return revenue

    def get_top_selling_products(self, k=10, date_filter=None, month_filter=None):
        class ProductSale:
            def __init__(self, pid, qty):
                self.product_id = pid
                self.quantity = qty
        
        sales_list = DoublyLinkedList()
        for b in self.bills:
            if b.status == 1:
                if date_filter and b.time_created != date_filter:
                    continue
                if month_filter and not b.time_created.endswith(month_filter):
                    continue
                for detail in b.details:
                    found = False
                    curr = sales_list.head
                    while curr:
                        if curr.val.product_id == detail.product_id:
                            curr.val.quantity += detail.quantity
                            found = True
                            break
                        curr = curr.next
                    if not found:
                        sales_list.append(ProductSale(detail.product_id, detail.quantity))
                
        sales_list.bubble_sort("quantity", reverse=True)
        
        top_k = DoublyLinkedList()
        curr = sales_list.head
        count = 0
        while curr and count < k:
            top_k.append(curr.val)
            curr = curr.next
            count += 1
        return top_k

"""Quản lý khách hàng, sản phẩm"""
class CustomerManager:
    def __init__(self, initial_data=None):
        self.customers = initial_data if initial_data else DoublyLinkedList()

    def add_customer(self, customer: Customer):
        self.customers.bubble_sort("customer_id")
        if self.customers.binary_search("customer_id", customer.customer_id):
            print("Lỗi: Mã khách hàng đã tồn tại!")
            return False
        self.customers.append(customer)
        return True

    def find_customer(self, customer_id):
        self.customers.bubble_sort("customer_id")
        return self.customers.binary_search("customer_id", customer_id)
        
    def find_customers_by_name(self, name):
        return self.customers.linear_search("name", name)

    def update_customer(self, customer_id, new_name, new_phone, new_gender, new_customer_type):
        c = self.find_customer(customer_id)
        if c:
            c.name = new_name
            c.phone = new_phone
            c.gender = new_gender
            c.customer_type = new_customer_type
            return True
        return False

    def delete_customer(self, customer_id):
        curr = self.customers.head
        idx = 0
        while curr:
            if curr.val.customer_id == customer_id:
                self.customers.remove_at(idx)
                return True
            curr = curr.next
            idx += 1
        return False
        
    def get_all(self):
        return self.customers

class ProductManager:
    def __init__(self, initial_data=None):
        self.products = initial_data if initial_data else DoublyLinkedList()

    def add_product(self, product: Product):
        self.products.bubble_sort("product_id")
        if self.products.binary_search("product_id", product.product_id):
            print("Lỗi: Mã sản phẩm đã tồn tại!")
            return False
        self.products.append(product)
        return True

    def find_product(self, product_id):
        self.products.bubble_sort("product_id")
        return self.products.binary_search("product_id", product_id)

    def find_products_by_name(self, name):
        return self.products.linear_search("name", name)

    def update_product(self, product_id, new_name, new_price, new_unit, new_category, new_min_quantity, new_discount_rate):
        p = self.find_product(product_id)
        if p:
            p.name = new_name
            p.price = new_price
            p.unit = new_unit
            p.category = new_category
            p.min_quantity = new_min_quantity
            p.discount_rate = new_discount_rate
            return True
        return False

    def delete_product(self, product_id):
        curr = self.products.head
        idx = 0
        while curr:
            if curr.val.product_id == product_id:
                self.products.remove_at(idx)
                return True
            curr = curr.next
            idx += 1
        return False

    def get_all(self):
        return self.products