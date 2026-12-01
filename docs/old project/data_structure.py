"""Cấu trúc dữ liệu và các thuật toán tự cài đặt"""
class DoublyNode: # Nút trong danh sách liên kết đôi
    def __init__(self, val, next = None, prev = None):
        self.val = val 
        self.next = next
        self.prev = prev

class DoublyLinkedList: # Danh sách liên kết đôi
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def get_node_at(self, index): # Trả về nút ở index bất kỳ (bắt đầu từ 0)
        if index < 0 or index >= self.size:
            raise IndexError("Lỗi: Index vượt quá giới hạn của danh sách!")
          
        if index < self.size // 2:
            curr = self.head
            for _ in range(index):
                curr = curr.next
        else:
            curr = self.tail
            for _ in range(self.size - 1 - index):
                curr = curr.prev
        return curr
    
    def get_value_at(self, index): # Chỉ trả về giá trị của nút ở index bất kỳ
        curr = self.get_node_at(index)
        return curr.val

    def prepend(self, val): # Thêm vào đầu danh sách
        new_node = DoublyNode(val)

        if self.tail is None:
            self.head = self.tail = new_node
        else:
            self.head.prev = new_node
            new_node.next = self.head
            self.head = new_node

        self.size += 1

    def append(self, val): # Thêm vào cuối danh sách
        new_node = DoublyNode(val)

        if self.head is None: 
            self.head = self.tail = new_node
        else:
            self.tail.next = new_node
            new_node.prev = self.tail
            self.tail = new_node

        self.size += 1

    def insert_at(self, index, val): # Thêm vào index bất kỳ
        if index == 0:
            return self.prepend(val)
        if index == self.size:
            return self.append(val)

        new_node = DoublyNode(val)
        curr = self.get_node_at(index)

        prev_node = curr.prev
        prev_node.next = new_node
        new_node.prev = prev_node
        new_node.next = curr
        curr.prev = new_node

        self.size += 1
    
    def update_at(self, index, val): # Cập nhật index bất kỳ
        curr = self.get_node_at(index)
        curr.val = val

    def remove_head(self): # Xoá phần tử đầu tiên của danh sách
        if self.head is None:
            return
        
        if self.head == self.tail:
            self.head = self.tail = None
        else:
            self.head = self.head.next
            self.head.prev = None

        self.size -= 1
    
    def remove_tail(self): # Xoá phần tử cuối cùng của danh sách
        if self.head is None:
            return
        
        if self.head == self.tail:
            self.head = self.tail = None
        else:
            self.tail = self.tail.prev
            self.tail.next = None

        self.size -= 1

    def remove_at(self, index): # Xoá phần tử bất kỳ của danh sách
        if index == 0:
            return self.remove_head()
        if index == self.size - 1:
            return self.remove_tail()

        curr = self.get_node_at(index)
        curr.prev.next = curr.next
        curr.next.prev = curr.prev

        self.size -= 1
    
    def clear(self): # Xoá toàn bộ danh sách
        self.head = None
        self.tail = None
        self.size = 0
    
    def __len__(self):
        return self.size 

    def __iter__(self):
        curr = self.head         
        while curr is not None:  
            yield curr.val       
            curr = curr.next  
            
    """ Các thuật toán tìm kiếm và sắp xếp """
    def bubble_sort(self, attr_name, reverse=False): 
        if self.size < 2:
            return

        for i in range(self.size - 1):
            swapped = False
            curr = self.head 
            while curr is not None and curr.next is not None:
                val_current = getattr(curr.val, attr_name)
                val_next = getattr(curr.next.val, attr_name)
                if (not reverse and val_current > val_next) or (reverse and val_current < val_next):
                    curr.val, curr.next.val = curr.next.val, curr.val
                    swapped = True
                curr = curr.next 
            if not swapped:
                break

    def linear_search(self, attr_name, keyword): 
        results = DoublyLinkedList() 
        curr = self.head
        while curr is not None:
            attr_value = str(getattr(curr.val, attr_name)).lower()
            if str(keyword).lower() in attr_value:
                results.append(curr.val)
            curr = curr.next
        return results 

    def binary_search(self, attr_name, target_value): 
        low = 0
        high = self.size - 1
        while low <= high:
            mid = (low + high) // 2
            mid_node = self.get_node_at(mid) 
            mid_value = getattr(mid_node.val, attr_name)
            if mid_value == target_value:
                return mid_node.val 
            elif mid_value < target_value:
                low = mid + 1
            else:
                high = mid - 1      
        return None 

    def filter(self, condition_func): 
        results = DoublyLinkedList()
        curr = self.head
        while curr is not None:
            if condition_func(curr.val):
                results.append(curr.val)
            curr = curr.next
        return results
