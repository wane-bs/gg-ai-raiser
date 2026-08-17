"""
Module Google Gemini API Profiler
Tầng 3B: Tích hợp Google Gemini API (#BuildwithGoogleAI)
"""

import os
import time
import logging
from typing import Dict, Any, Optional
import google.generativeai as genai

logger = logging.getLogger(__name__)

class GeminiRiskProfiler:
    """
    Kết nối Google Gemini API để sinh hồ sơ phân tích hành vi và chẩn đoán rủi ro (GenAI Profiler).
    """

    DEFAULT_MODEL_NAME = "gemini-2.5-flash"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.is_configured = False
        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.is_configured = True
            except Exception as e:
                logger.warning(f"Không thể cấu hình Gemini API: {e}")

    def generate_content_with_retry(
        self,
        prompt: str,
        max_retries: int = 3,
        temperature: float = 0.2
    ) -> Optional[str]:
        """
        Gọi Gemini API với cơ chế Exponential Backoff khi gặp lỗi Rate Limit (429).
        """
        if not self.is_configured:
            return None

        for attempt in range(max_retries):
            try:
                model = genai.GenerativeModel(self.DEFAULT_MODEL_NAME)
                response = model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=temperature,
                        max_output_tokens=1000
                    )
                )
                if response and response.text:
                    return response.text.strip()
            except Exception as e:
                wait_seconds = 2 ** attempt
                logger.warning(f"Lỗi gọi Gemini API (Attempt {attempt+1}/{max_retries}): {e}. Chờ {wait_seconds}s...")
                time.sleep(wait_seconds)

        return None
