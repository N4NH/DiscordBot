"""Discord Cog quản lý các lệnh Slash Command /horror start và /horror stop,
quản lý đa session (multi-session) theo channel và dọn dẹp tài nguyên.
"""

import asyncio
import logging
import os
from typing import Dict, Optional, Set
import discord
from discord import app_commands
from discord.ext import commands

from .ai_service import HorrorAIService
from .session import HorrorSession

logger = logging.getLogger("HorrorGameCog")


def get_allowed_ai_users() -> Set[str]:
    """Lấy danh sách các username, user ID hoặc global_name được phép dùng AI từ biến môi trường ALLOWED_AI_USERS."""
    allowed = set()
    env_users = os.getenv("ALLOWED_AI_USERS", "")
    if env_users:
        for u in env_users.split(","):
            u_clean = u.strip().lower()
            if u_clean:
                allowed.add(u_clean)
    return allowed


def is_user_allowed_ai(user: discord.User | discord.Member) -> bool:
    """Kiểm tra xem người dùng có nằm trong danh sách chỉ định ALLOWED_AI_USERS trong file .env không."""
    allowed = get_allowed_ai_users()
    if not allowed:
        return False

    username = (user.name or "").lower().strip()
    user_id = str(user.id).strip()
    global_name = (user.global_name or "").lower().strip()

    return (
        username in allowed
        or user_id in allowed
        or global_name in allowed
    )


class HorrorGameCog(commands.Cog, name="Interactive Horror"):
    """Cog Trò chơi Trinh thám Kinh dị Tương tác."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        # Quản lý Session theo Channel: channel_id -> HorrorSession
        self.active_sessions: Dict[int, HorrorSession] = {}
        # Dịch vụ sinh kịch bản AI
        self.ai_service = HorrorAIService()

    async def _cleanup_session(self, channel_id: int):
        """Callback dọn dẹp session khi game kết thúc hoặc bị hủy."""
        if channel_id in self.active_sessions:
            self.active_sessions.pop(channel_id, None)
            logger.info(f"Đã dọn dẹp và giải phóng bộ nhớ session tại kênh ID: {channel_id}")

    def cog_unload(self):
        """Hủy tất cả các game session đang chạy nếu cog bị unload."""
        for channel_id, session in list(self.active_sessions.items()):
            if session.is_running and session.game_task and not session.game_task.done():
                session.game_task.cancel()
        self.active_sessions.clear()

    # Nhóm lệnh slash command: /horror
    horror_group = app_commands.Group(
        name="horror",
        description="Hệ thống Trò chơi Trinh thám Kinh dị Tương tác điều khiển bởi AI",
        default_permissions=discord.Permissions(manage_channels=True),
    )

    @horror_group.command(
        name="start",
        description="Khởi tạo một ván chơi Trinh thám Kinh dị Tương tác mới trong kênh này",
    )
    @app_commands.describe(
        the_loai="Gợi ý thể loại/bối cảnh cho AI (Có thể chọn menu hoặc gõ tự do)",
        thoi_gian_vote="Thời gian biểu quyết cho mỗi lựa chọn (30 - 300 giây, mặc định 60)",
    )
    @app_commands.choices(
        the_loai=[
            app_commands.Choice(
                name="👻 Ma Á Đông - Bùa chú & Oan hồn",
                value="Ma Á Đông - Bùa chú, trùng tang, oan hồn áo đỏ, miếu hoang, phong thủy tà đạo",
            ),
            app_commands.Choice(
                name="⛪ Ma Âu Mỹ - Quỷ ám & Tu viện đổ nát",
                value="Ma Âu Mỹ - Quỷ ám, lễ trừ tà, tu viện cổ đổ nát, tiếng Latinh bị nguyền",
            ),
            app_commands.Choice(
                name="🏙️ Quái đàm đô thị - Thang máy & Chung cư cũ",
                value="Quái đàm đô thị - Camera CCTV lúc 3h sáng, thang máy tầng 13, hầm gửi xe hoang",
            ),
            app_commands.Choice(
                name="🏚️ Kinh dị dân gian - Ngôi làng tà giáo",
                value="Kinh dị dân gian - Ngôi làng cô lập vùng cao, hủ tục hiến tế người sống kỳ bí",
            ),
            app_commands.Choice(
                name="🏥 Bệnh viện tâm thần bỏ hoang",
                value="Bệnh viện tâm thần bỏ hoang thập niên 70, thí nghiệm phi nhân tính dưới tầng hầm",
            ),
            app_commands.Choice(
                name="🐙 Kinh dị vũ trụ - Điên loạn (Lovecraft)",
                value="Kinh dị vũ trụ Lovecraftian - Sự điên loạn tột cùng, không gian bẻ cong, thực thể bóng tối",
            ),
        ]
    )
    async def horror_start(
        self,
        interaction: discord.Interaction,
        the_loai: Optional[str] = "Quái đàm đô thị",
        thoi_gian_vote: Optional[int] = 60,
    ):
        """Bắt đầu một ván game mới."""
        # 1. Kiểm tra quyền hạn: Chỉ những người trong ALLOWED_AI_USERS mới được dùng AI
        member = interaction.user
        if not isinstance(member, discord.Member):
            await interaction.response.send_message(
                "❌ Lệnh này chỉ có thể sử dụng trong kênh máy chủ Discord!", ephemeral=True
            )
            return

        # Kiểm tra danh sách người được phép dùng AI (ALLOWED_AI_USERS trong .env)
        if not is_user_allowed_ai(member):
            await interaction.response.send_message(
                "⛔ **Từ chối quyền sử dụng AI!**\n"
                "Tính năng này gọi API AI sinh kịch bản tốn phí (token), vì vậy chỉ những người có tên trong danh sách "
                "`ALLOWED_AI_USERS` (ở file `.env`) mới được phép khởi tạo ván chơi.\n"
                "👉 *Vui lòng liên hệ Chủ bot/Quản trị viên để được cấp quyền nhé!*",
                ephemeral=True,
            )
            return

        # Kiểm tra quyền quản lý kênh hoặc admin trong server
        is_authorized = (
            member.guild_permissions.administrator
            or member.guild_permissions.manage_channels
        )
        if not is_authorized:
            await interaction.response.send_message(
                "⛔ **Từ chối quyền truy cập!** Bạn cần có quyền `Quản lý Kênh` (Manage Channels) hoặc `Quản trị viên` (Administrator) trong server để bắt đầu ván chơi.",
                ephemeral=True,
            )
            return

        channel_id = interaction.channel_id
        # 2. Kiểm tra xem channel này đã có game đang chạy hay chưa
        if channel_id in self.active_sessions:
            current_session = self.active_sessions[channel_id]
            if current_session.is_running:
                await interaction.response.send_message(
                    f"⚠️ **Kênh này hiện đang có một vụ án đang diễn ra!**\n"
                    f"Vụ án: **{current_session.script_data.get('title', 'Đang điều tra')}**\n"
                    f"Hãy hoàn thành hoặc dùng lệnh `/horror stop` để hủy ván chơi cũ trước khi bắt đầu ván mới.",
                    ephemeral=True,
                )
                return

        # 3. Chuẩn hóa thời gian vote (30 - 300 giây)
        if thoi_gian_vote < 30:
            thoi_gian_vote = 30
        elif thoi_gian_vote > 300:
            thoi_gian_vote = 300

        the_loai_clean = (the_loai or "Quái đàm đô thị").strip()

        # Defer interaction vì quá trình gọi AI cần từ 2-6 giây
        await interaction.response.defer()

        # 4. Gửi thông báo đang chuẩn bị kịch bản
        status_msg = await interaction.followup.send(
            f"🕯️ **Đang triệu hồi AI để biên soạn kịch bản vụ án...**\n"
            f"> Thể loại: *{the_loai_clean}*\n"
            f"> Thời gian mỗi lượt vote: *{thoi_gian_vote}s*\n"
            f"*(Vui lòng đợi giây lát, cánh cửa bóng tối sắp mở ra...)*"
        )

        try:
            # 5. Gọi AI sinh kịch bản (JSON Mode)
            script_data = await self.ai_service.generate_script(genre=the_loai_clean)

            # 6. Khởi tạo HorrorSession cho channel này
            session = HorrorSession(
                channel=interaction.channel,
                host=member,
                genre=the_loai_clean,
                vote_duration=thoi_gian_vote,
                script_data=script_data,
                on_finish_callback=self._cleanup_session,
            )

            # Lưu vào active_sessions
            self.active_sessions[channel_id] = session

            # Xóa hoặc cập nhật status_msg
            try:
                await status_msg.delete()
            except Exception:
                pass

            # Bắt đầu vòng đời game dưới dạng Task nền
            session.game_task = asyncio.create_task(session.run())

        except Exception as e:
            logger.error(f"Lỗi khi khởi động ván chơi: {e}", exc_info=True)
            self.active_sessions.pop(channel_id, None)
            await interaction.followup.send(
                f"❌ **Không thể khởi động vụ án:** `{e}`. Vui lòng thử lại sau!",
                ephemeral=True,
            )

    @horror_group.command(
        name="stop",
        description="Dừng ván chơi trinh thám kinh dị hiện tại trong kênh này và dọn dẹp bộ nhớ",
    )
    async def horror_stop(self, interaction: discord.Interaction):
        """Hủy ván game hiện tại."""
        member = interaction.user
        if not isinstance(member, discord.Member):
            await interaction.response.send_message(
                "❌ Lệnh này chỉ có thể sử dụng trong máy chủ Discord!", ephemeral=True
            )
            return

        channel_id = interaction.channel_id
        session = self.active_sessions.get(channel_id)

        if not session or not session.is_running:
            await interaction.response.send_message(
                "ℹ️ Hiện tại không có ván chơi trinh thám kinh dị nào đang diễn ra trong kênh này.",
                ephemeral=True,
            )
            return

        # Kiểm tra quyền: Admin, Manage Channels, Quản trò (Host) hoặc người trong ALLOWED_AI_USERS
        is_host = member.id == session.host.id
        is_admin = member.guild_permissions.administrator or member.guild_permissions.manage_channels
        is_allowed_ai = is_user_allowed_ai(member)

        if not (is_host or is_admin or is_allowed_ai):
            await interaction.response.send_message(
                f"⛔ **Từ chối quyền hạn!** Chỉ Quản trò (<@{session.host.id}>), Quản trị viên hoặc người được cấp quyền AI mới có thể hủy ván chơi này.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:
            # Dừng session
            await session.stop(stopped_by=member)
            # Dọn dẹp session khỏi danh sách active
            await self._cleanup_session(channel_id)

            await interaction.followup.send(
                "✅ Đã hủy bỏ ván chơi và giải phóng toàn bộ tài nguyên trong kênh thành công!",
                ephemeral=True,
            )
        except Exception as e:
            logger.error(f"Lỗi khi dừng session: {e}", exc_info=True)
            await interaction.followup.send(
                f"⚠️ Đã xảy ra lỗi khi hủy ván chơi: `{e}`", ephemeral=True
            )


async def setup(bot: commands.Bot):
    await bot.add_cog(HorrorGameCog(bot))

