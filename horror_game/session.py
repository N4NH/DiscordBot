"""Quản lý trạng thái và chu trình trò chơi Horror Mystery Game cho từng Channel (Session).
"""

import asyncio
import logging
import random
import time
from typing import Callable, Coroutine, Dict, List, Optional
import discord

from .config import (
    COLOR_BAD_END,
    COLOR_DEFAULT,
    COLOR_INTRO,
    COLOR_STORY,
    COLOR_TRUE_END,
    COLOR_TRUTH,
    COLOR_TWISTED_END,
    COLOR_VOTE,
    EMOJI_CANDLE,
    EMOJI_CLOCK,
    EMOJI_DECISION,
    EMOJI_EYE,
    EMOJI_GHOST,
    EMOJI_KNIFE,
    EMOJI_LOCK,
    EMOJI_SKULL,
    EMOJI_TRUTH,
)
from .views import HorrorVoteView

logger = logging.getLogger("HorrorSession")


class HorrorSession:
    def __init__(
        self,
        channel: discord.TextChannel,
        host: discord.Member,
        genre: str,
        vote_duration: int,
        script_data: dict,
        on_finish_callback: Callable[[int], Coroutine],
    ):
        self.channel = channel
        self.host = host
        self.genre = genre
        self.vote_duration = vote_duration
        self.script_data = script_data
        self.on_finish_callback = on_finish_callback

        # Trạng thái biểu quyết: user_id -> option_key
        self.user_votes: Dict[int, str] = {}
        self.current_options: Dict[str, str] = {}
        self.current_question: str = ""
        self.current_view: Optional[HorrorVoteView] = None
        self.current_vote_msg: Optional[discord.Message] = None

        # Trạng thái game
        self.is_running = True
        self.is_stopped = False
        self.vote_event = asyncio.Event()
        self.game_task: Optional[asyncio.Task] = None

    def cast_vote(self, user_id: int, option_key: str):
        """Ghi nhận hoặc ghi đè phiếu của người chơi."""
        self.user_votes[user_id] = option_key

    async def refresh_vote_embed(self):
        """Cập nhật số lượng phiếu hiển thị trực tiếp lên Message Embed."""
        if not self.current_vote_msg or not self.current_options:
            return

        try:
            embed = self._build_vote_embed(is_closed=False)
            await self.current_vote_msg.edit(embed=embed, view=self.current_view)
        except discord.NotFound:
            pass
        except Exception as e:
            logger.debug(f"Không thể cập nhật vote embed: {e}")

    def _build_vote_embed(self, is_closed: bool = False, winner: Optional[str] = None) -> discord.Embed:
        """Tạo Embed hiển thị câu hỏi và tình hình bỏ phiếu."""
        embed = discord.Embed(
            title=f"{EMOJI_DECISION} {self.current_question}",
            color=COLOR_INTRO if is_closed else COLOR_VOTE,
        )

        # Đếm số phiếu cho từng phương án
        vote_counts = {k: 0 for k in self.current_options.keys()}
        for choice in self.user_votes.values():
            if choice in vote_counts:
                vote_counts[choice] += 1

        total_votes = sum(vote_counts.values())

        description_lines = []
        for key, desc in self.current_options.items():
            count = vote_counts.get(key, 0)
            percent = (count / total_votes * 100) if total_votes > 0 else 0
            # Tạo thanh hiển thị trực quan
            bar_length = int(percent / 10)
            bar = "█" * bar_length + "░" * (10 - bar_length)
            
            check_mark = " 🏆 (Được chọn)" if (is_closed and winner == key) else ""
            description_lines.append(
                f"**[{key}] {desc}**\n`{bar}` **{count}** phiếu ({percent:.0f}%){check_mark}\n"
            )

        embed.description = "\n".join(description_lines)

        if is_closed:
            embed.set_footer(
                text=f"{EMOJI_LOCK} Biểu quyết đã kết thúc | Tổng số phiếu: {total_votes}",
                icon_url=self.host.display_avatar.url if self.host.display_avatar else None,
            )
        else:
            embed.set_footer(
                text=f"{EMOJI_CLOCK} Thời gian: {self.vote_duration}s | Quản trò: {self.host.display_name} có thể chốt sớm",
                icon_url=self.host.display_avatar.url if self.host.display_avatar else None,
            )

        return embed

    async def trigger_vote_end(self, reason: str = ""):
        """Kích hoạt kết thúc bỏ phiếu sớm."""
        if not self.vote_event.is_set():
            self.vote_event.set()

    async def _send_paragraphs(self, paragraphs: List[str]):
        """Cơ chế Kể Chuyện Tạo Không Khí (Atmospheric Storytelling):
        Gửi từng câu cách nhau từ 2-4 giây kèm giả lập typing để tạo cảm giác hồi hộp, nghẹt thở.
        """
        for p in paragraphs:
            if self.is_stopped:
                return

            p_clean = p.strip()
            if not p_clean:
                continue

            # Tính toán độ trễ tự nhiên theo độ dài câu (dao động từ 2.0 đến 3.8 giây)
            delay = min(3.8, max(2.0, len(p_clean) * 0.04))

            # Giả lập trạng thái typing của Discord
            async with self.channel.typing():
                await asyncio.sleep(delay)

            if self.is_stopped:
                return

            # Gửi câu văn với định dạng u ám, bí ẩn
            await self.channel.send(f"> *{p_clean}*")

        # Nghỉ nhẹ sau mỗi đoạn kể chuyện trước khi tới câu hỏi
        await asyncio.sleep(1.5)

    async def _run_vote_stage(self, question: str, options: Dict[str, str]) -> str:
        """Thực hiện một phiên biểu quyết (hiển thị buttons, đếm ngược, tổng hợp kết quả)."""
        self.user_votes.clear()
        self.current_options = options
        self.current_question = question
        self.vote_event.clear()

        # Tạo View và Embed
        view = HorrorVoteView(session=self, options=options, duration=self.vote_duration)
        self.current_view = view

        embed = self._build_vote_embed(is_closed=False)
        self.current_vote_msg = await self.channel.send(
            content=f"⚠️ **ĐIỂM RẼ NHÁNH SINH TỬ** — Mọi người hãy biểu quyết hành động tiếp theo!",
            embed=embed,
            view=view,
        )

        # Chờ đến khi hết giờ hoặc có người chốt sớm
        try:
            await asyncio.wait_for(self.vote_event.wait(), timeout=float(self.vote_duration))
        except asyncio.TimeoutError:
            pass

        if self.is_stopped:
            return list(options.keys())[0]

        # Vô hiệu hoá tất cả nút bấm
        await view.disable_all()

        # Tổng hợp kết quả phiếu bầu
        vote_counts = {k: 0 for k in options.keys()}
        for choice in self.user_votes.values():
            if choice in vote_counts:
                vote_counts[choice] += 1

        max_votes = max(vote_counts.values()) if vote_counts else 0

        # Lọc các phương án đạt số phiếu cao nhất
        candidates = [opt for opt, count in vote_counts.items() if count == max_votes]

        decision_msg = ""
        if max_votes == 0:
            # Không ai bầu: Chọn ngẫu nhiên
            winning_opt = random.choice(list(options.keys()))
            decision_msg = (
                f"{EMOJI_GHOST} **Không ai dám đưa ra quyết định!**\n"
                f"Định mệnh nghiệt ngã đã tự động đẩy cả nhóm theo phương án: "
                f"**[{winning_opt}] {options[winning_opt]}**!"
            )
        elif len(candidates) > 1:
            # Phiếu hòa: Random giữa các phương án hòa
            winning_opt = random.choice(candidates)
            tied_names = ", ".join([f"**[{c}]**" for c in candidates])
            decision_msg = (
                f"⚖️ **Số phiếu biểu quyết ngang nhau giữa {tied_names} ({max_votes} phiếu)!**\n"
                f"Một tia chớp bất ngờ lóe lên, số phận đã chọn: "
                f"**[{winning_opt}] {options[winning_opt]}**!"
            )
        else:
            # Một phương án thắng đa số
            winning_opt = candidates[0]
            decision_msg = (
                f"🎯 **Biểu quyết kết thúc!** Đa số đã đồng thuận chọn ({max_votes} phiếu):\n"
                f"👉 **[{winning_opt}] {options[winning_opt]}**!"
            )

        # Cập nhật lại Embed với trạng thái đã khóa và phương án chiến thắng
        closed_embed = self._build_vote_embed(is_closed=True, winner=winning_opt)
        try:
            await self.current_vote_msg.edit(embed=closed_embed, view=view)
        except Exception:
            pass

        await self.channel.send(decision_msg)
        await asyncio.sleep(2.0)
        return winning_opt

    async def run(self):
        """Vòng lặp điều khiển toàn bộ tiến trình ván chơi từ Màn 1 -> Màn 2 -> Kết cục -> Chân tướng."""
        try:
            # 1. Gửi thông điệp mở màn
            title = self.script_data.get("title", "Án Mạng Trong Sương Mù")
            case_id = self.script_data.get("case_id", "CASE-XXX")

            intro_embed = discord.Embed(
                title=f"{EMOJI_SKULL} {title}",
                description=(
                    f"**Mã hồ sơ:** `{case_id}`\n"
                    f"**Thể loại:** *{self.genre}*\n"
                    f"**Quản trò:** <@{self.host.id}>\n"
                    f"**Thời gian mỗi lượt vote:** `{self.vote_duration}s`\n\n"
                    f"🕯️ *Hãy chú ý từng manh mối và âm thanh rùng rợn. Một quyết định sai lầm có thể phải trả giá bằng mạng sống...*"
                ),
                color=COLOR_INTRO,
            )
            intro_embed.set_footer(text="Trò chơi trinh thám kinh dị tương tác | Bắt đầu khởi chiếu")
            await self.channel.send(embed=intro_embed)
            await asyncio.sleep(3.0)

            # 2. MÀN 1 (ACT 1)
            act_1 = self.script_data.get("act_1", {})
            act_1_paragraphs = act_1.get("paragraphs", [])
            act_1_question = act_1.get("question", "Các bạn sẽ làm gì tiếp theo?")
            act_1_options = act_1.get("options", {"A": "Phương án A", "B": "Phương án B"})

            await self.channel.send(f"📜 **— MÀN 1: BƯỚC VÀO VÙNG TỐI —**")
            await self._send_paragraphs(act_1_paragraphs)

            if self.is_stopped:
                return

            choice_1 = await self._run_vote_stage(act_1_question, act_1_options)

            if self.is_stopped:
                return

            # 3. MÀN 2 (ACT 2 - THEO NHÁNH ĐÃ CHỌN)
            act_2 = self.script_data.get("act_2", {})
            branch_key = f"branch_{choice_1}"
            branch_data = act_2.get(branch_key)

            # Fallback nếu AI trả về key khác
            if not branch_data:
                branch_data = act_2.get("branch_A") or list(act_2.values())[0]

            act_2_paragraphs = branch_data.get("paragraphs", [])
            act_2_question = branch_data.get("question", "Các bạn ứng biến thế nào?")
            act_2_options = branch_data.get("options", {})

            await self.channel.send(f"\n🩸 **— MÀN 2: ĐỐI MẶT HIỂM HỌA —**")
            await self._send_paragraphs(act_2_paragraphs)

            if self.is_stopped:
                return

            choice_2 = await self._run_vote_stage(act_2_question, act_2_options)

            if self.is_stopped:
                return

            # 4. MÀN 3 (ACT 3 - CAO TRÀO TỬ THẦN & QUYẾT ĐỊNH TỐI HẬU)
            act_3 = self.script_data.get("act_3", {})
            act_3_paragraphs = act_3.get("paragraphs", [])
            act_3_question = act_3.get("question", "QUYẾT ĐỊNH SINH TỬ TỐI HẬU:")
            act_3_options = act_3.get("options", {"1": "Phương án 1", "2": "Phương án 2", "3": "Phương án 3"})

            await self.channel.send(f"\n💀 **— MÀN 3: CAO TRÀO TỬ THẦN —**")
            await self._send_paragraphs(act_3_paragraphs)

            if self.is_stopped:
                return

            final_choice = await self._run_vote_stage(act_3_question, act_3_options)

            if self.is_stopped:
                return

            # 5. ĐOẠN KẾT (ENDINGS)
            endings = self.script_data.get("endings", {})
            ending_data = endings.get(str(final_choice)) or endings.get(final_choice)
            if not ending_data:
                # Tìm ending bất kỳ phù hợp
                ending_data = list(endings.values())[0]

            end_type = ending_data.get("type", "Kết Cục")
            end_paragraphs = ending_data.get("paragraphs", [])

            # Chọn màu và icon theo loại kết cục
            if "true" in end_type.lower():
                end_color = COLOR_TRUE_END
                end_emoji = "🌟"
            elif "twisted" in end_type.lower():
                end_color = COLOR_TWISTED_END
                end_emoji = "🌀"
            else:
                end_color = COLOR_BAD_END
                end_emoji = "💀"

            await self.channel.send(f"\n{end_emoji} **— HỒI KẾT: {end_type.upper()} —**")
            await self._send_paragraphs(end_paragraphs)

            # Lấy thông tin đánh giá thám tử (Outcome Summary)
            rating = ending_data.get("rating", "6/10")
            detective_verdict = ending_data.get("detective_verdict", "Cuộc điều tra sinh tử đã khép lại.")
            taunt_message = ending_data.get("taunt_message", "Có dám làm lại ván nữa để cày bằng được True End?")

            # Tính toán thanh sao đánh giá (thang điểm 10)
            try:
                score = int(str(rating).split("/")[0].strip())
                score = max(1, min(10, score))
            except Exception:
                score = 6
            stars = "★" * score + "☆" * (10 - score)

            # Gửi Bảng Tổng Kết & Đánh Giá Thám Tử
            summary_embed = discord.Embed(
                title=f"🕵️ BẢNG TỔNG KẾT & ĐÁNH GIÁ THÁM TỬ",
                color=end_color,
            )
            summary_embed.add_field(
                name="🎭 Kết Cục Đạt Được",
                value=f"**{end_emoji} {end_type}** *(Quyết định sinh tử: `[{final_choice}]`)*",
                inline=False,
            )
            summary_embed.add_field(
                name="📊 Điểm Nhạy Bén Thám Tử",
                value=f"`{stars}` **{score}/10**",
                inline=False,
            )
            summary_embed.add_field(
                name="🔍 Nhận Xét Nghiệp Vụ",
                value=f"*{detective_verdict}*",
                inline=False,
            )
            summary_embed.add_field(
                name="🔥 Lời Khiêu Chiến Quản Trò",
                value=f"👉 **{taunt_message}**\n*(Gõ `/horror start` ngay để lập phòng phục thù!)*",
                inline=False,
            )
            summary_embed.set_footer(text="Trò chơi trinh thám kinh dị tương tác | Đánh giá năng lực sinh tồn")
            await self.channel.send(embed=summary_embed)
            await asyncio.sleep(4.0)

            # 6. CHÂN TƯỚNG TOÀN CẢNH (EPILOGUE TRUTH)
            epilogue_truth = self.script_data.get("epilogue_truth", "Không có lời giải thích nào thêm.")
            async with self.channel.typing():
                await asyncio.sleep(3.5)

            truth_embed = discord.Embed(
                title=f"{EMOJI_TRUTH} CHÂN TƯỚNG SỰ VIỆC (EPILOGUE)",
                description=f"*{epilogue_truth}*",
                color=COLOR_TRUTH,
            )
            truth_embed.set_footer(text="Hồ sơ vụ án đã chính thức được khép lại.")
            await self.channel.send(embed=truth_embed)

        except asyncio.CancelledError:
            logger.info(f"Session tại channel {self.channel.id} đã bị hủy.")
        except Exception as e:
            logger.error(f"Lỗi không mong muốn trong session {self.channel.id}: {e}", exc_info=True)
            await self.channel.send(f"⚠️ **Đã xảy ra sự cố trong quá trình diễn ra vụ án:** `{e}`")
        finally:
            self.is_running = False
            # Gọi callback để dọn dẹp khỏi active_sessions
            await self.on_finish_callback(self.channel.id)

    async def stop(self, stopped_by: discord.Member):
        """Hủy ván chơi ngay lập tức và dọn dẹp bộ nhớ."""
        if self.is_stopped:
            return

        self.is_stopped = True
        self.is_running = False
        self.vote_event.set()

        if self.current_view:
            await self.current_view.disable_all()
            if self.current_vote_msg:
                try:
                    await self.current_vote_msg.edit(view=self.current_view)
                except Exception:
                    pass

        if self.game_task and not self.game_task.done():
            self.game_task.cancel()

        stop_embed = discord.Embed(
            title=f"{EMOJI_LOCK} VỤ ÁN ĐÃ BỊ HỦY BỎ",
            description=f"Ván chơi đã được dừng bởi **{stopped_by.display_name}**. Toàn bộ dữ liệu phiên chơi trong kênh này đã được dọn dẹp.",
            color=COLOR_BAD_END,
        )
        await self.channel.send(embed=stop_embed)

