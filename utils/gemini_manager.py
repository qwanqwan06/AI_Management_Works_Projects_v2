# utils/gemini_manager.py

import os
import time
from langchain_google_genai import ChatGoogleGenerativeAI
from google.api_core.exceptions import ResourceExhausted, ServiceUnavailable, InternalServerError


class GeminiKeyManager:
    def __init__(self):
        # 1. Load Keys từ biến môi trường
        keys_str = os.getenv("GEMINI_API_KEYS", "")
        self.api_keys = [k.strip() for k in keys_str.split(",") if k.strip()]

        if not self.api_keys:
            # Fallback nhẹ nhàng nếu lỡ quên set key (để không crash app ngay khi khởi động)
            print("⚠️ [Analytics Manager] Chưa cấu hình GEMINI_API_KEYS. Sẽ lỗi nếu gọi Analytics.")
            self.api_keys = ["MISSING_KEY"]

        self.model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.current_key_index = 0
        print(f"🚀 [Analytics Manager] Đã load {len(self.api_keys)} Keys. Model: {self.model_name}")

    def _get_current_key(self) -> str:
        return self.api_keys[self.current_key_index]

    def _rotate_key(self):
        """Chuyển sang key tiếp theo trong danh sách vòng tròn"""
        old_key = self._get_current_key()
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
        new_key = self._get_current_key()
        
        # Log che key để bảo mật
        old_mask = f"...{old_key[-4:]}" if len(old_key) > 4 else "INVALID"
        new_mask = f"...{new_key[-4:]}" if len(new_key) > 4 else "INVALID"
        
        print(f"🔄 [Key Rotation] Key {old_mask} bị lỗi/hết hạn. ➡️ Đổi sang Key {new_mask}")

    def get_llm(self) -> ChatGoogleGenerativeAI:
        """Tạo đối tượng LLM mới với Key hiện tại"""
        current_key = self._get_current_key()

        # 👇 [DEBUG QUAN TRỌNG] Kiểm tra xem key có bị dính ký tự lạ không
        masked_key = f"{current_key[:5]}...{current_key[-4:]}" if len(current_key) > 10 else "SHORT/INVALID"
        print(f"🧐 [DEBUG GEMINI] Đang dùng Key: '{masked_key}' (Độ dài: {len(current_key)})")

        return ChatGoogleGenerativeAI(
            model=self.model_name,
            google_api_key=current_key,
            temperature=0.3,  # Chuyên gia phân tích cần chính xác, ít sáng tạo bừa
            convert_system_message_to_human=True
        )

    def invoke_with_retry(self, messages, max_retries=3):
        """
        Hàm gọi model thông minh: Tự động đổi key khi gặp lỗi Quota.
        """
        attempt = 0
        # Cho phép thử lại số lần = số lượng key + max_retries
        limit = len(self.api_keys) + max_retries

        while attempt < limit:
            try:
                llm = self.get_llm()
                # print(f"🔌 [Analytics] Đang gọi Gemini (Key Index: {self.current_key_index})...")

                # Gọi API
                return llm.invoke(messages)

            except (ResourceExhausted, ServiceUnavailable) as e:
                # Bắt đúng lỗi hết tiền/hết quota của Google
                print(f"⚠️ [Analytics Error] Quota Exceeded: {str(e)}")
                print("♻️ Đang kích hoạt cơ chế ĐẢO KEY...")

                self._rotate_key()  # Đổi key
                attempt += 1
                time.sleep(1)  # Nghỉ 1s

            except Exception as e:
                print(f"❌ [Analytics Critical Error]: {str(e)}")
                raise e  # Lỗi khác (Code/Prompt) thì văng lỗi luôn

        raise Exception("⛔ Tất cả Key đều đã thử nhưng vẫn thất bại! Vui lòng thêm Key mới.")


# Export instance để dùng chung
analytics_engine = GeminiKeyManager()