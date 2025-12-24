# utils/groq_manager.py

import os
from itertools import cycle
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

class GroqKeyManager:
    def __init__(self):keys_str = os.getenv("GROQ_API_KEYS", "") or os.getenv("GROQ_API_KEY", "")
        # 1. Load danh sách key (Ưu tiên số nhiều, fallback số ít)
        
        
        # Làm sạch chuỗi key (Xóa dấu ngoặc, khoảng trắng nếu lỡ nhập sai)
        cleaned_str = keys_str.replace('"', '').replace("'", "").replace("[", "").replace("]", "")
        self.keys = [k.strip() for k in cleaned_str.split(",") if k.strip()]

        self.model_name = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

        # 2. LOGIC AN TOÀN: Nếu không có key, dùng key giả để App không bị sập
        if not self.keys:
            print("⚠️ [Groq Manager] CẢNH BÁO: Không tìm thấy Key nào! App sẽ chạy ở chế độ chờ.")
            self.keys = ["MISSING_KEY_PLEASE_CHECK_ENV"]
        
        self.key_cycle = cycle(self.keys)
        self.current_key = next(self.key_cycle)

        # Log trạng thái (Che key để bảo mật)
        masked_key = f"{self.current_key[:5]}...{self.current_key[-4:]}" if len(self.current_key) > 10 else "INVALID"
        print(f"🚀 [Groq Manager] Init Model: {self.model_name}")
        print(f"🔑 [Groq Manager] Active Key: {masked_key} (Total: {len(self.keys)})")

    def _rotate_key(self):
        """Chuyển sang key tiếp theo"""
        if len(self.keys) <= 1:
            print("⚠️ [Groq Rotate] Chỉ có 1 key, không thể đảo!")
            return self.current_key

        old_key = self.current_key
        self.current_key = next(self.key_cycle)
        print(f"🔄 [Groq Rotate] ...{old_key[-4:]} ➡ ...{self.current_key[-4:]}")
        return self.current_key

    def get_llm(self, temperature=0):
        """Trả về model Groq với key hiện tại"""
        # Kiểm tra phút chót: Nếu key là giả thì báo lỗi lúc GỌI (chứ không phải lúc khởi động)
        if self.current_key == "MISSING_KEY_PLEASE_CHECK_ENV":
            raise ValueError("❌ [Runtime Error] Chưa cấu hình GROQ_API_KEYS trên Render!")

        return ChatGroq(
            model=self.model_name,
            temperature=temperature,
            api_key=self.current_key,
            max_retries=1 
        )

# Singleton Instance
groq_engine = GroqKeyManager()