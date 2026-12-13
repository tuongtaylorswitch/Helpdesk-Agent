
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


# Các loại ý định khách hàng có thể gửi
class Intent(str, Enum):
    ORDER_STATUS = "order_status"
    INVENTORY_CHECK = "inventory_check"
    PRODUCT_INQUIRY = "product_inquiry"
    WARRANTY_RETURN = "warranty_return"
    PAYMENT_PROMOTION = "payment_promotion"
    OTHER = "other"


# Schema kết quả phân loại
class IntentSchema(BaseModel):
    intent: Intent = Field(
        description="Ý định chính của khách hàng"
    )

    order_id: Optional[str] = Field(
        default=None,
        description="Mã đơn hàng nếu khách hàng cung cấp"
    )

    phone: Optional[str] = Field(
        default=None,
        description="Số điện thoại nếu khách hàng cung cấp"
    )
