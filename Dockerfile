# Dockerfile tối ưu hóa cho Google Cloud Run (#BuildwithGoogleAI)
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8080

WORKDIR /app

# Cài đặt các gói hệ thống tối thiểu
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Cài đặt Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Sao chép mã nguồn và cấu hình
COPY src/ ./src/
COPY configs/ ./configs/
COPY docs/ ./docs/

EXPOSE 8080

# Chạy Uvicorn server lắng nghe trên biến môi trường $PORT của Cloud Run
CMD exec uvicorn src.api.main:app --host 0.0.0.0 --port $PORT
