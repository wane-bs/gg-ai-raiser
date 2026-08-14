---
name: fastapi-docker-cloudrun
description: >-
  Hướng dẫn đóng gói ứng dụng FastAPI, cấu hình Dockerfile tối ưu và triển khai lên dịch vụ Google Cloud Run.
---

# FastAPI, Docker & Google Cloud Run Deployment Guide

Skill này hướng dẫn quy trình đóng gói API Backend của dự án `ai-riser` (sử dụng FastAPI) thành Container Docker và triển khai lên hạ tầng Google Cloud Run (`#BuildwithGoogleAI` demo deployment).

---

## 1. Cấu trúc FastAPI App (`src/api`)

FastAPI đóng vai trò là giao diện API chính để nhận dữ liệu hồ sơ tín dụng khách hàng, chạy mô hình dự báo ML và gọi Gemini API để xuất báo cáo.

### Cấu trúc mã nguồn cơ bản (`src/api/main.py`):
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
from src.models.predict import predict_risk
from src.tracking.profiler import generate_risk_profile

app = FastAPI(title="AI Debt Evader Tracking API", version="1.0.0")

class CreditProfileInput(BaseModel):
    client_features: Dict[str, Any]

@app.post("/api/v1/predict-risk")
def api_predict_risk(data: CreditProfileInput):
    try:
        # 1. Chạy mô hình ML dự báo xác suất trốn nợ
        prob, shap_values = predict_risk(data.client_features)
        
        # 2. Sinh báo cáo chẩn đoán bằng tiếng Việt thông qua Gemini API
        client_data = {**data.client_features, "ml_probability": prob}
        report = generate_risk_profile(client_data, shap_values)
        
        return {
            "status": "success",
            "risk_probability": prob,
            "diagnostic_report": report
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

---

## 2. Dockerfile Tối ưu hóa cho Cloud Run

Để giảm thời gian khởi động (cold start) trên Cloud Run, Dockerfile cần được xây dựng nhẹ nhất có thể bằng cách sử dụng python-slim image và tối ưu hóa cache layer.

### Nội dung Dockerfile đề xuất:
```dockerfile
# Sử dụng base image Python slim chính thức
FROM python:3.11-slim

# Thiết lập các tham số môi trường tối ưu cho Python
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8080

WORKDIR /app

# Cài đặt các thư viện hệ thống cần thiết (nếu có compile dependencies)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy và cài đặt thư viện dependencies trước để tối ưu cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ mã nguồn dự án
COPY src/ ./src/
COPY configs/ ./configs/

# Chạy ứng dụng thông qua uvicorn lắng nghe trên cổng được cấu hình bởi Cloud Run
CMD exec uvicorn src.api.main:app --host 0.0.0.0 --port $PORT
```

---

## 3. Quy trình Triển khai Google Cloud Run

Google Cloud Run tự động scale-to-zero khi không có traffic, giúp tối ưu chi phí vận hành.

### Lệnh Build và Deploy bằng `gcloud CLI`:

1. **Build Container Image trên Cloud Build**:
   ```bash
   gcloud builds submit --tag gcr.io/[PROJECT_ID]/ai-debt-evader
   ```

2. **Deploy Container lên Cloud Run**:
   ```bash
   gcloud run deploy ai-debt-evader-service \
       --image gcr.io/[PROJECT_ID]/ai-debt-evader \
       --platform managed \
       --region asia-east1 \
       --allow-unauthenticated \
       --set-env-vars GEMINI_API_KEY="YOUR_API_KEY_HERE"
   ```

> [!WARNING]
> Không bao giờ commit API Key vào Git. Luôn sử dụng flag `--set-env-vars` lúc deploy hoặc tích hợp dịch vụ **Google Secret Manager** để truyền API Key một cách an toàn.
