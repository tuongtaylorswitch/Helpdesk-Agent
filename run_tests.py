from pathlib import Path
from agent import run_agent

# 3 câu hỏi mẫu
test_cases = [
    "Tôi muốn kiểm tra đơn hàng DH001.",
    "iPhone 17 Pro Max còn hàng không?",
    "Tôi muốn kiểm tra đơn hàng của mình.",
]

# Tạo thư mục runs nếu chưa tồn tại
RUNS_DIR = Path(__file__).parent / "runs"
RUNS_DIR.mkdir(exist_ok=True)

output_file = RUNS_DIR / "buoi1.txt"

with open(output_file, "w", encoding="utf-8") as f:
    for index, question in enumerate(test_cases, start=1):
        print(f"\n========== TEST {index} ==========")
        print("Khách hàng:", question)

        # Chạy Agent
        answer = run_agent(question)
        print("TechWorld:", answer)

        # Ghi kết quả vào file
        f.write(f"========== TEST {index} ==========\n")
        f.write(f"Khách hàng: {question}\n")
        f.write(f"TechWorld: {answer}\n\n")

print(f"\nĐã lưu kết quả tại: {output_file}")
