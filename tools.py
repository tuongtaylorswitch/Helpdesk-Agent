
import json
from pathlib import Path

# Đường dẫn đến thư mục data
DATA_DIR = Path(__file__).parent / "data"


def load_json(filename):
    """Đọc dữ liệu từ file JSON."""
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_order(order_id: str, phone: str = None):
    """
    Tra cứu thông tin đơn hàng theo mã đơn.
    Nếu có số điện thoại, kiểm tra số điện thoại tương ứng.
    """
    orders = load_json("orders.json")

    order = orders.get(order_id)

    if order is None:
        return {
            "success": False,
            "message": "Không tìm thấy đơn hàng."
        }

    # Kiểm tra số điện thoại nếu khách có cung cấp
    if phone is not None and order["phone"] != phone:
        return {
            "success": False,
            "message": "Số điện thoại không khớp với đơn hàng."
        }

    return {
        "success": True,
        "order_id": order_id,
        "data": order
    }


def check_inventory(product_id: str):
    """
    Kiểm tra thông tin và số lượng tồn kho sản phẩm.
    """
    inventory = load_json("inventory.json")

    product = inventory.get(product_id)

    if product is None:
        return {
            "success": False,
            "message": "Không tìm thấy sản phẩm."
        }

    return {
        "success": True,
        "product_id": product_id,
        "data": product
    }
