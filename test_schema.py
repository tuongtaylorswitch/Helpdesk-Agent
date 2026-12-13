from schemas import IntentSchema

result = IntentSchema(
    intent="order_status",
    order_id="DH001",
    phone="0901234567"
)

print(result)
print(result.model_dump())