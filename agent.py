import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from tools import get_order, check_inventory

# ==========================================
# 1. INITIALIZE CLIENT
# ==========================================
load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)
MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# ==========================================
# 2. DEFINE TOOLS
# ==========================================
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_order",
            "description": "Tra cứu thông tin đơn hàng theo mã đơn và số điện thoại.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Mã đơn hàng"
                    },
                    "phone": {
                        "type": "string",
                        "description": "Số điện thoại khách hàng (nếu có)"
                    }
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_inventory",
            "description": "Kiểm tra số lượng tồn kho của sản phẩm.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "string",
                        "description": "Mã sản phẩm"
                    }
                },
                "required": ["product_id"]
            }
        }
    }
]

# ==========================================
# 3. TOOL DISPATCHER
# ==========================================
TOOL_REGISTRY = {
    "get_order": get_order,
    "check_inventory": check_inventory,
}


def dispatch_tool(tool_name: str, arguments: dict) -> dict:
    """Thực thi tool tương ứng với tên và tham số từ LLM."""
    func = TOOL_REGISTRY.get(tool_name)
    if func is None:
        return {"success": False, "message": f"Tool '{tool_name}' không tồn tại."}
    try:
        return func(**arguments)
    except TypeError as e:
        return {"success": False, "message": f"Tham số không hợp lệ cho '{tool_name}': {e}"}


# ==========================================
# 4. AGENT LOOP (STEP BUDGET + LOOP DETECTOR)
# ==========================================
MAX_STEPS = 5
MAX_REPEATS = 3

SYSTEM_PROMPT = (
    "Bạn là trợ lý chăm sóc khách hàng (helpdesk) của cửa hàng. "
    "Hãy sử dụng các công cụ được cung cấp để tra cứu đơn hàng hoặc kiểm tra tồn kho khi cần. "
    "Nếu khách hàng chưa cung cấp đủ thông tin (ví dụ thiếu mã đơn hàng), hãy hỏi lại khách hàng "
    "thay vì tự bịa ra dữ liệu."
)


def run_agent(user_message: str) -> str:
    """Chạy vòng lặp agent với giới hạn bước và phát hiện lặp."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]

    last_signature = None
    repeat_count = 0

    for step in range(MAX_STEPS):
        print(f"[Step {step + 1}/{MAX_STEPS}] Đang gọi LLM...")

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )

        message = response.choices[0].message
        messages.append(message)

        # Nếu LLM không gọi tool, trả về câu trả lời cuối cùng
        if not message.tool_calls:
            return message.content or ""

        # Xử lý từng tool call trong bước hiện tại
        for tool_call in message.tool_calls:
            tool_name = tool_call.function.name
            try:
                arguments = json.loads(tool_call.function.arguments or "{}")
            except json.JSONDecodeError:
                arguments = {}

            # Loop Detector: kiểm tra hành động lặp liên tiếp
            signature = (tool_name, json.dumps(arguments, sort_keys=True))
            if signature == last_signature:
                repeat_count += 1
            else:
                last_signature = signature
                repeat_count = 1

            if repeat_count >= MAX_REPEATS:
                print(f"[Loop Detector] Phát hiện lặp {MAX_REPEATS} lần liên tiếp: {signature}. Dừng agent.")
                return "Xin lỗi, hệ thống phát hiện thao tác bị lặp lại nên đã dừng xử lý. Vui lòng thử lại."

            print(f"  -> Gọi tool: {tool_name}({arguments})")
            result = dispatch_tool(tool_name, arguments)
            print(f"  <- Kết quả: {result}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result, ensure_ascii=False),
            })

    print(f"[Step Budget] Đã đạt giới hạn {MAX_STEPS} bước.")
    return "Xin lỗi, yêu cầu vượt quá số bước xử lý cho phép. Vui lòng thử lại hoặc cung cấp thêm thông tin."


if __name__ == "__main__":
    print("Helpdesk Agent sẵn sàng (gõ 'exit' hoặc 'quit' để thoát).")
    while True:
        user_input = input("\nBạn: ").strip()
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            break
        reply = run_agent(user_input)
        print(f"\nAgent: {reply}")
