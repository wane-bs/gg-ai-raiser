"""
Module Google Gemini / Google AI Studio Profiler
Tầng 3B: Tích hợp Google AI Studio (google.genai SDK & google.generativeai fallback)
"""

import os
import time
import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)

# Model preference hierarchy: scan lowest available model first for efficiency & stability
MODEL_VERSIONS = ["gemini-1.5-flash", "gemini-2.0-flash", "gemini-2.5-flash"]

class GeminiRiskProfiler:
    """
    Kết nối Google AI Studio (Gemini API) để sinh hồ sơ phân tích hành vi và chẩn đoán rủi ro (GenAI Profiler).
    Ưu tiên SDK mới google.genai, tự động fallback sang google.generativeai hoặc Antigravity Template.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.is_configured = False
        self.use_new_sdk = False
        self.genai_client = None

        if self.api_key:
            # Ngăn chặn cuộc gọi mạng HTTP bên ngoài trong quá trình chạy Pytest để đảm bảo tốc độ và tránh Timeout
            if "PYTEST_CURRENT_TEST" in os.environ:
                self.is_configured = False
                logger.info("Đang chạy trong môi trường kiểm thử Pytest. Đã vô hiệu hóa cuộc gọi mạng Gemini API.")
                return

            # 1. Thử nghiệm kết nối qua SDK mới google.genai (Google AI Studio)
            try:
                from google import genai
                self.genai_client = genai.Client(api_key=self.api_key)
                self.use_new_sdk = True
                self.is_configured = True
                logger.info("Đã cấu hình Google AI Studio qua SDK google.genai thành công.")
            except ImportError:
                # 2. Fallback sang google.generativeai SDK cũ nếu thiếu thư viện new SDK
                try:
                    import google.generativeai as legacy_genai
                    legacy_genai.configure(api_key=self.api_key)
                    self.legacy_genai = legacy_genai
                    self.is_configured = True
                    logger.info("Đã cấu hình Google Gemini API qua SDK legacy google.generativeai thành công.")
                except Exception as e:
                    logger.warning(f"Không thể cấu hình Google Gemini API: {e}")
            except Exception as e:
                # Fallback sang legacy SDK
                try:
                    import google.generativeai as legacy_genai
                    legacy_genai.configure(api_key=self.api_key)
                    self.legacy_genai = legacy_genai
                    self.is_configured = True
                    logger.info("Fallback cấu hình Google Gemini API legacy thành công.")
                except Exception as ex:
                    logger.warning(f"Không thể khởi tạo Gemini API client: {ex}")

    def generate_content_with_retry(
        self,
        prompt: str,
        max_retries: int = 3,
        temperature: float = 0.2
    ) -> Optional[str]:
        """
        Gọi Gemini API thử nghiệm từ phiên bản model thấp nhất (gemini-1.5-flash) đến các phiên bản cao hơn,
        kết hợp cơ chế Exponential Backoff khi gặp lỗi Rate Limit (429) hoặc mạng.
        """
        if not self.is_configured:
            return None

        # Thử quét lần lượt các model sẵn có (từ thấp nhất gemini-1.5-flash)
        for model_name in MODEL_VERSIONS:
            for attempt in range(max_retries):
                try:
                    if self.use_new_sdk and self.genai_client:
                        response = self.genai_client.models.generate_content(
                            model=model_name,
                            contents=prompt,
                        )
                        if response and response.text:
                            logger.info(f"Sinh nội dung XAI thành công qua Google AI Studio (Model: {model_name})")
                            return response.text.strip()
                    elif hasattr(self, 'legacy_genai'):
                        model = self.legacy_genai.GenerativeModel(model_name)
                        response = model.generate_content(
                            prompt,
                            generation_config=self.legacy_genai.types.GenerationConfig(
                                temperature=temperature,
                                max_output_tokens=1500
                            )
                        )
                        if response and response.text:
                            logger.info(f"Sinh nội dung XAI thành công qua Legacy Gemini API (Model: {model_name})")
                            return response.text.strip()
                except Exception as e:
                    err_msg = str(e)
                    if "404" in err_msg or "NOT_FOUND" in err_msg or "not found" in err_msg:
                        logger.warning(f"Model {model_name} không khả dụng (404 Not Found), bỏ qua...")
                        break
                    wait_seconds = 2 ** attempt
                    logger.warning(f"Lỗi gọi Gemini API {model_name} (Attempt {attempt+1}/{max_retries}): {e}. Chờ {wait_seconds}s...")
                    time.sleep(wait_seconds)

        return None
