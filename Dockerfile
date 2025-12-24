# Sử dụng Python 3.11 bản slim (bản rút gọn siêu nhẹ, khoảng 100-150MB thay vì 1GB)
FROM python:3.11-slim

# Thiết lập thư mục làm việc
WORKDIR /app

# 1. Cài đặt các thư viện hệ thống cần thiết (nếu có dùng tools OS)
# build-essential giúp compile một số thư viện python nặng
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 2. Copy file requirements trước để tận dụng Docker Cache
COPY requirements.txt .

# 3. Cài đặt thư viện Python
# --no-cache-dir: Không lưu cache file cài đặt -> Giảm dung lượng ảnh
RUN pip install --no-cache-dir -r requirements.txt --use-deprecated=legacy-resolver

# 4. Copy toàn bộ code vào image
COPY . .

# 5. Mở port 8000 (Port mặc định của Chainlit)
EXPOSE 8001

# 6. Lệnh chạy ứng dụng
# --host 0.0.0.0 là BẮT BUỘC để chạy trên container/server
ENTRYPOINT ["python", "api.py"]