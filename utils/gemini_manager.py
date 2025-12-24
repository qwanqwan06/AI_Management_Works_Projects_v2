# utils/gemini_manager.py

import os
import time
from langchain_google_genai import ChatGoogleGenerativeAI
from google.api_core.exceptions import ResourceExhausted, ServiceUnavailable
from dotenv import load_dotenv

load_dotenv()

class GeminiKeyManager:
    def __init__(self):
        # 1. Load Keys từ biến môi trường (Hỗ trợ cả Key lẻ và Key list)
        keys_str = os.getenv("GEMINI_API_KEYS", "") or os.getenv("GEMINI_API_KEY", "")
        
        # 🛡️ LOGIC LÀM SẠCH CHUỖI (QUAN TRỌNG): Loại bỏ dấu ngoặc, dấu cách thừa
        cleaned_str = keys_str.replace('"', '').replace("'", "").replace("[", "").replace("]", "")
        
        # Tách chuỗi thành danh sách
        self.api_keys = [k.strip() for k in cleaned_str.split(",") if k.strip()]

        if not self.api_keys:
            # Fallback nhẹ nhàng để không crash app
            print("⚠️ [Analytics Manager] Chưa cấu hình GEMINI_API_KEYS. App vẫn chạy nhưng Analytics sẽ lỗi.")
            self.api_keys = ["MISSING_KEY"]

        self.model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.current_key_index = 0
        
        # Log debug (Che key)
        first_key_mask = f"{self.api_keys[0][:5]}..." if len(self.api_keys[0]) > 5 else "INVALID"
        print(f"🚀 [Analytics Manager] Đã load {len(self.api_keys)} Keys. Active: {first_key_mask}")

    def _get_current_key(self) -> str:
        return self.api_keys[self.current_key_index]

    def _rotate_key(self):
        """Chuyển sang key tiếp theo"""
        if len(self.api_keys) <= 1:
            print("⚠️ [Analytics] Chỉ có 1 key Gemini, không thể đảo!")
            return

        old_key = self._get_current_key()
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
        new_key = self._get_current_key()
        
        # Log bảo mật
        old_mask = f"...{old_key[-4:]}" if len(old_key) > 4 else "INVALID"
        new_mask = f"...{new_key[-4:]}" if len(new_key) > 4 else "INVALID"
        
        print(f"🔄 [Key Rotation] Key {old_mask} bị lỗi. ➡️ Đổi sang Key {new_mask}")

    def get_llm(self) -> ChatGoogleGenerativeAI:
        """Tạo đối tượng LLM mới với Key hiện tại"""
        current_key = self._get_current_key()

        # Check nhanh runtime
        if current_key == "MISSING_KEY":
             raise ValueError("❌ [Runtime Error] Chưa cấu hình GEMINI_API_KEYS!")

        return ChatGoogleGenerativeAI(
            model=self.model_name,
            google_api_key=current_key,
            temperature=0.3,
            convert_system_message_to_human=True,
            max_retries=1 # Tắt retry ngầm để tự quản lý
        )

    def invoke_with_retry(self, messages, max_retries=3):
        """
        Hàm gọi model thông minh: Tự động đổi key khi gặp lỗi Quota.
        """
        attempt = 0
        limit = len(self.api_keys) + max_retries

        while attempt < limit:
            try:
                llm = self.get_llm()
                return llm.invoke(messages)

            except (ResourceExhausted, ServiceUnavailable) as e:
                print(f"⚠️ [Analytics Error] Quota Exceeded: {str(e)}")
                print("♻️ Đang kích hoạt cơ chế ĐẢO KEY...")
                self._rotate_key()
                attempt += 1
                time.sleep(1)

            except Exception as e:
                print(f"❌ [Analytics Critical Error]: {str(e)}")
                raise e 

        raise Exception("⛔ Tất cả Key Gemini đều đã thử nhưng vẫn thất bại!")

# Export instance
analytics_engine = GeminiKeyManager()