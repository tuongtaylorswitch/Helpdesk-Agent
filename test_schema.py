
from tools import get_order, check_inventory

# Test 1: Tra cứu đơn hàng
print("=== ORDER LOOKUP ===")
print(get_order("DH001"))

# Test 2: Tra cứu đơn hàng với số điện thoại
print("\n=== ORDER LOOKUP WITH PHONE ===")
print(get_order("DH001", "0901234567"))

# Test 3: Kiểm tra tồn kho
print("\n=== INVENTORY CHECK ===")
print(check_inventory("iphone_17_pro_max"))

# Test 4: Sản phẩm hết hàng
print("\n=== OUT OF STOCK ===")
print(check_inventory("airpods_4"))

# Test 5: Không tìm thấy đơn hàng
print("\n=== INVALID ORDER ===")
print(get_order("DH999"))
