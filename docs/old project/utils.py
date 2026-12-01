"""Các công cụ khác (ví dụ xử lý chuỗi, xoá màn hình,... không liên quan tới nghiệp vụ chính)"""
import os
from models import Product, Customer, Bill, BillDetail
from data_structure import DoublyLinkedList

def load_file(file_path, parse_func):
    """
    Nạp dữ liệu vào file để hệ thống sử dụng.
    Nhận đường dẫn của file và hàm parse_func chuyển đổi từ chữ thành đối tượng (tuỳ thuộc vào đối tượng) làm tham số.
    """
    data_list = DoublyLinkedList()
    if not os.path.exists(file_path):
        return data_list
    
    with open(file_path, "r", encoding = "utf-8") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            parts = line.split(',')

            parsed_object = parse_func(parts)
            data_list.append(parsed_object)
    
    return data_list

def save_file(file_path, data_list, format_func):
    """
    Ghi dữ liệu mới vào file
    Nnhận đường dẫn của file, danh sách cần lưu, hàm format_func chuyển đổi từ đối tượng thành chữ (tuỳ thuộc vào đối tượng) làm tham số.
    """
    with open(file_path, "w", encoding = "utf-8") as file:
        for item in data_list:
            line_string = format_func(item)
            file.write(line_string + "\n")

def parse_product(parts):
    return Product(
        parts[0],
        parts[1],
        float(parts[2]),
        parts[3],
        parts[4],
        int(parts[5]),
        float(parts[6])
    )

def format_product(product):
    return f"{product.product_id},{product.name},{product.price},{product.unit},{product.category},{product.min_quantity},{product.discount_rate}"

def parse_customer(parts):
    return Customer(
        parts[0],
        parts[1],
        parts[2],
        int(parts[3]),
        int(parts[4])
    )

def format_customer(customer):
    return f"{customer.customer_id},{customer.name},{customer.phone},{customer.gender},{customer.customer_type}"

def parse_bill(parts):
    bill = Bill(parts[0], parts[1], parts[2], parts[3])
    for i in range(4, len(parts)):
        detail_parts = parts[i].split(';')

        bill_detail = BillDetail(
            detail_parts[0],
            int(detail_parts[1]),
            float(detail_parts[2]),
            float(detail_parts[3]),
        )

        bill.details.append(bill_detail)
    
    return bill

def format_bill(bill):
    result_string = f"{bill.bill_id},{bill.customer_id},{bill.time_created},{bill.vat}"
    
    for detail in bill.details:
        detail_string = f"{detail.product_id};{detail.quantity};{detail.current_price};{detail.current_discount}"
        result_string += f",{detail_string}" 

    return result_string

def load_products(file_path):
    return load_file(file_path, parse_product)

def save_product(file_path, product_list):
    return save_file(file_path, product_list, format_product)

def load_customer(file_path):
    return load_file(file_path, parse_customer)

def save_customers(file_path, customer_list):
    save_file(file_path, customer_list, format_customer)

def load_bill(file_path):
    return load_file(file_path, parse_bill)

def save_bills(file_path, bill_list):
    save_file(file_path, bill_list, format_bill)

def get_string_input(prompt, allow_empty=True):
    while True:
        val = input(prompt)
        if val == '-1':
            return val
        if ';' in val or ',' in val or '|' in val:
            print("Lỗi: Không được chứa các ký tự ; , |")
            continue
        if not allow_empty and val.strip() == "":
            print("Lỗi: Mã không được để trống!")
            continue
        return val

def get_int_input(prompt, allow_cancel=False, min_val=None, max_val=None):
    while True:
        val = input(prompt)
        if allow_cancel and val == '-1':
            return None
        try:
            num = int(val)
            if min_val is not None and num < min_val:
                print(f"Lỗi: Giá trị không được nhỏ hơn {min_val}.")
                continue
            if max_val is not None and num > max_val:
                print(f"Lỗi: Giá trị không được lớn hơn {max_val}.")
                continue
            return num
        except ValueError:
            print("Lỗi: Vui lòng nhập một số nguyên hợp lệ.")

def get_float_input(prompt, allow_cancel=False, min_val=None, max_val=None):
    while True:
        val = input(prompt)
        if allow_cancel and val == '-1':
            return None
        try:
            num = float(val)
            if min_val is not None and num < min_val:
                print(f"Lỗi: Giá trị không được nhỏ hơn {min_val}.")
                continue
            if max_val is not None and num > max_val:
                print(f"Lỗi: Giá trị không được lớn hơn {max_val}.")
                continue
            return num
        except ValueError:
            print("Lỗi: Vui lòng nhập một số thực hợp lệ.")

def get_date_input(prompt, is_month_only=False):
    while True:
        val = input(prompt)
        if val == '-1':
            return '-1'
        
        parts = val.split('/')
        if is_month_only:
            if len(parts) != 2:
                print("Lỗi: Vui lòng nhập theo định dạng MM/YYYY.")
                continue
            try:
                month, year = int(parts[0]), int(parts[1])
                if year < 2000 or year > 2100 or month < 1 or month > 12:
                    print("Lỗi: Tháng/Năm không hợp lệ (Năm từ 2000-2100).")
                    continue
                return f"{month:02d}/{year}"
            except ValueError:
                print("Lỗi: Vui lòng nhập số hợp lệ.")
        else:
            if len(parts) != 3:
                print("Lỗi: Vui lòng nhập theo định dạng DD/MM/YYYY.")
                continue
            try:
                day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
                if year < 2000 or year > 2100 or month < 1 or month > 12 or day < 1:
                    print("Lỗi: Ngày/Tháng/Năm không tồn tại (Năm từ 2000-2100).")
                    continue
                
                days_in_month = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
                if month == 2 and ((year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)):
                    days_in_month[2] = 29
                    
                if day > days_in_month[month]:
                    print("Lỗi: Số ngày vượt quá số ngày tối đa của tháng.")
                    continue
                    
                return f"{day:02d}/{month:02d}/{year}"
            except ValueError:
                print("Lỗi: Vui lòng nhập số hợp lệ.")
