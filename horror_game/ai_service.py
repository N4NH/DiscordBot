"""Dịch vụ AI sinh kịch bản trinh thám kinh dị tương tác với chế độ Strict JSON Mode.
Hỗ trợ cả OpenAI API / OpenAI-Compatible (vGPT, DeepSeek, Groq...) và Google Gemini API.
"""

import copy
import json
import logging
import os
import re
from typing import Any, Dict, Optional
from openai import AsyncOpenAI

from .config import FALLBACK_SCRIPT, HORROR_SYSTEM_PROMPT

logger = logging.getLogger("HorrorAIService")


class HorrorAIService:
    def __init__(self):
        """Khởi tạo AI Service.
        Tự động nhận diện cấu hình từ biến môi trường:
        1. GEMINI_API_KEY (nếu dùng Google Gemini chính thức qua OpenAI-compatible endpoint)
        2. AI_BASE_URL, AI_API_KEY, AI_MODEL (cấu hình OpenAI-compatible có sẵn trong .env của bot)
        """
        gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
        base_url = os.getenv("AI_BASE_URL", "").strip()
        api_key = os.getenv("AI_API_KEY", "").strip()
        model_name = os.getenv("AI_MODEL", "").strip()

        # Nếu người dùng có GEMINI_API_KEY chuyên dụng cho Gemini
        if gemini_key:
            self.base_url = "https://generativelanguage.googleapis.com/v1beta/openai/"
            self.api_key = gemini_key
            self.model = model_name or "gemini-1.5-flash"
        else:
            self.base_url = base_url or "https://api.openai.com/v1"
            self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
            self.model = model_name or "gpt-4o-mini"

        # Khởi tạo AsyncOpenAI client
        self.client: Optional[AsyncOpenAI] = None
        if self.api_key:
            self.client = AsyncOpenAI(
                api_key=self.api_key,
                base_url=self.base_url,
                timeout=60.0,
            )

    def is_configured(self) -> bool:
        """Kiểm tra xem API Key đã được cấu hình hay chưa."""
        return bool(self.api_key and self.client)

    @staticmethod
    def _clean_markdown_json(text: str) -> str:
        """Loại bỏ triệt để markdown fences như ```json ... ``` hoặc ký tự thừa ngoài JSON."""
        cleaned = text.strip()
        # Xóa các định dạng ```json hoặc ``` ở đầu và cuối
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"\s*```$", "", cleaned)

        # Tìm vị trí bắt đầu của JSON object '{' và kết thúc '}'
        start_idx = cleaned.find("{")
        end_idx = cleaned.rfind("}")
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            cleaned = cleaned[start_idx : end_idx + 1]

        return cleaned

    @staticmethod
    def _validate_schema(data: Any) -> bool:
        """Kiểm tra tính hợp lệ và cấu trúc các trường của kịch bản 3 Màn."""
        if not isinstance(data, dict):
            return False

        required_root_keys = [
            "case_id",
            "title",
            "truth",
            "act_1",
            "act_2",
            "act_3",
            "endings",
            "epilogue_truth",
        ]
        for key in required_root_keys:
            if key not in data:
                logger.warning(f"Thiếu root key: {key}")
                return False

        # Kiểm tra act_1
        act_1 = data.get("act_1", {})
        if not isinstance(act_1, dict):
            return False
        if not isinstance(act_1.get("paragraphs"), list) or not act_1["paragraphs"]:
            return False
        if "question" not in act_1 or "options" not in act_1:
            return False
        if not isinstance(act_1["options"], dict) or "A" not in act_1["options"] or "B" not in act_1["options"]:
            return False

        # Kiểm tra act_2
        act_2 = data.get("act_2", {})
        if not isinstance(act_2, dict):
            return False
        if "branch_A" not in act_2 or "branch_B" not in act_2:
            return False

        branch_a = act_2["branch_A"]
        if not isinstance(branch_a.get("paragraphs"), list) or "question" not in branch_a or "options" not in branch_a:
            return False

        branch_b = act_2["branch_B"]
        if not isinstance(branch_b.get("paragraphs"), list) or "question" not in branch_b or "options" not in branch_b:
            return False

        # Kiểm tra act_3
        act_3 = data.get("act_3", {})
        if not isinstance(act_3, dict):
            return False
        if not isinstance(act_3.get("paragraphs"), list) or not act_3["paragraphs"]:
            return False
        if "question" not in act_3 or "options" not in act_3:
            return False
        if not isinstance(act_3["options"], dict) or not act_3["options"]:
            return False

        # Kiểm tra endings
        endings = data.get("endings", {})
        if not isinstance(endings, dict) or not endings:
            return False
        for end_val in endings.values():
            if not isinstance(end_val, dict):
                return False
            if "type" not in end_val or not isinstance(end_val.get("paragraphs"), list):
                return False

        return True

    def _load_custom_lore(self) -> str:
        """Đọc và tổng hợp toàn bộ tư liệu kinh dị từ các file .txt trong thư mục custom_lore/."""
        lore_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "custom_lore")
        if not os.path.exists(lore_dir):
            return ""

        lore_snippets = []
        try:
            for filename in os.listdir(lore_dir):
                if filename.endswith(".txt"):
                    filepath = os.path.join(lore_dir, filename)
                    with open(filepath, "r", encoding="utf-8") as f:
                        content = f.read().strip()
                        if content:
                            lore_snippets.append(f"--- [TƯ LIỆU: {filename}] ---\n{content}")
        except Exception as e:
            logger.warning(f"Lỗi khi đọc custom lore: {e}")

        return "\n\n".join(lore_snippets)

    async def generate_script(self, genre: str = "Quái đàm đô thị") -> Dict[str, Any]:
        """Tạo kịch bản kinh dị ngẫu nhiên bằng LLM API.
        Sử dụng Structured JSON Output, temperature=0.7, custom lore book và chống ngáo cốt truyện.
        """
        custom_lore = self._load_custom_lore()
        lore_section = ""
        if custom_lore:
            lore_section = (
                f"\n\n[KHO TƯ LIỆU & PHONG CÁCH KINH DỊ THAM KHẢO]:\n"
                f"{custom_lore}\n"
                f"Hãy hấp thụ văn phong, chi tiết cảm giác rợn người và các quy tắc tâm linh/ma quái ở trên "
                f"để sáng tạo cốt truyện thật sâu sắc, giật gân, ám ảnh tâm lý."
            )

        anti_cliche_rules = (
            "\n\n[QUY TẮC ĐỘ DÀI & ĐỘ KINH DỊ NẶNG ĐÔ - BẮT BUỘC]:\n"
            "1. ĐỘ DÀI: Cốt truyện PHẢI DÀI DẶN VÀ ĐẦY ĐẶN. Mảng paragraphs của 'act_1', 'act_2' và 'act_3' bắt buộc phải có từ 6 ĐẾN 9 ĐOẠN CÂU LIÊN TIẾP. Tuyệt đối KHÔNG viết ngắn cụt 3-4 câu.\n"
            "2. TỰ ĐỘNG BÔI ĐẬM MANH MỐI (**...**): Trong từng câu văn, BẮT BUỘC tự động bôi đậm các manh mối, vật chứng, quy tắc sinh tồn hoặc chi tiết đáng ngờ (ví dụ: **vòng bạc dính bột trắng**, **tiếng gõ 3 nhịp từ gầm giường**, **chiếc chìa khóa bằng đồng**). Giúp người chơi đọc lướt nhanh bắt được clue trong 60 giây đếm ngược.\n"
            "3. CỰC KỲ KINH DỊ & CHỐNG NGÁO: Tả thực cảm giác rùng rợn, âm thanh ma quái, mùi máu tanh, bóng đen bất động. Tuyệt đối không có kết thúc 'chỉ là giấc mơ' hay 'trò đùa'. Mọi sai lầm đều phải trả giá bằng máu và tính mạng.\n"
            "4. ĐÁNH GIÁ THÁM TỬ (OUTCOME SUMMARY): Trong từng ending, bắt buộc phải có 'rating' (thang điểm 10, ví dụ '9/10', '6/10', '2/10'), 'detective_verdict' (nhận xét nghiệp vụ ngắn gọn sắc bén) và 'taunt_message' (lời khích tướng cay cú kích thích chơi lại ván khác).\n"
            "5. LOGIC TRINH THÁM: 'epilogue_truth' phải là một bản giải trình chi tiết (3-5 câu dài), giải mã rõ ràng toàn bộ nguồn gốc tội ác/lời nguyền."
        )

        user_prompt = (
            f"Hãy sáng tác một kịch bản trinh thám kinh dị tương tác DÀI DẶN, ĐẦY ĐẶN và CỰC KỲ RÙNG RỢN.\n"
            f"- Thể loại / Bối cảnh yêu cầu: {genre}\n"
            f"- Ngôn ngữ: Tiếng Việt sắc lạnh, u ám, hồi hộp cao độ.\n"
            f"{anti_cliche_rules}"
            f"{lore_section}\n\n"
            f"- Yêu cầu định dạng: Bắt buộc trả về đúng cấu trúc JSON đã được quy định, tuyệt đối không chèn mã markdown code fence."
        )

        if not self.is_configured():
            logger.warning("API Key chưa được cấu hình. Sử dụng kịch bản dự phòng tích hợp sẵn.")
            return self._get_fallback_script(genre)

        try:
            # Gọi API với temperature=0.7 và JSON mode
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": HORROR_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.7,
                response_format={"type": "json_object"},
            )

            raw_content = response.choices[0].message.content or ""
            cleaned_json = self._clean_markdown_json(raw_content)

            parsed_data = json.loads(cleaned_json)

            # Kiểm tra tính toàn vẹn của kịch bản
            if self._validate_schema(parsed_data):
                logger.info(f"Đã sinh thành công kịch bản AI: '{parsed_data.get('title')}'")
                return parsed_data
            else:
                logger.error("Cấu trúc JSON do AI sinh ra không khớp schema yêu cầu. Chuyển sang fallback.")
                return self._get_fallback_script(genre)

        except Exception as e:
            logger.error(f"Lỗi khi gọi AI API sinh kịch bản: {e}. Kích hoạt kịch bản dự phòng.", exc_info=True)
            return self._get_fallback_script(genre)

    def _get_fallback_script(self, genre: str) -> Dict[str, Any]:
        """Trả về bản sao kịch bản dự phòng với thông tin điều chỉnh theo thể loại."""
        script = copy.deepcopy(FALLBACK_SCRIPT)
        script["genre"] = genre
        return script

