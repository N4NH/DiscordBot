"""Giao diện Discord UI Buttons & Views cho cơ chế Biểu Quyết (Voting) trong Game Kinh Dị.
"""

import asyncio
from typing import TYPE_CHECKING, Dict
import discord

from .config import EMOJI_LOCK, EMOJI_DECISION

if TYPE_CHECKING:
    from .session import HorrorSession


class HorrorVoteButton(discord.ui.Button):
    def __init__(self, option_key: str, option_desc: str):
        # Giới hạn nhãn nút hiển thị tối đa 80 ký tự theo chuẩn Discord
        short_desc = option_desc[:60] + "..." if len(option_desc) > 60 else option_desc
        super().__init__(
            label=f"{option_key}. {short_desc}",
            style=discord.ButtonStyle.primary,
            custom_id=f"vote_btn_{option_key}",
        )
        self.option_key = option_key
        self.option_desc = option_desc

    async def callback(self, interaction: discord.Interaction):
        view: HorrorVoteView = self.view
        if not view or view.is_locked:
            await interaction.response.send_message("⚠️ Biểu quyết đã kết thúc!", ephemeral=True)
            return

        user_id = interaction.user.id
        old_vote = view.session.user_votes.get(user_id)
        # Ghi nhận / Ghi đè phiếu bầu
        view.session.cast_vote(user_id, self.option_key)

        if old_vote and old_vote != self.option_key:
            msg = f"🔄 Bạn đã đổi lựa chọn từ **[{old_vote}]** sang: **[{self.option_key}] {self.option_desc}**!"
        else:
            msg = f"🗳️ Bạn đã biểu quyết phương án: **[{self.option_key}] {self.option_desc}**!\n*(Bạn có thể bấm nút khác bất cứ lúc nào để đổi ý)*"

        await interaction.response.send_message(msg, ephemeral=True)
        # Cập nhật số lượng phiếu hiển thị trên Embed
        await view.session.refresh_vote_embed()


class LockVoteButton(discord.ui.Button):
    def __init__(self):
        super().__init__(
            label="Chốt Phiếu Ngay",
            style=discord.ButtonStyle.danger,
            emoji=EMOJI_LOCK,
            custom_id="btn_lock_vote_now",
            row=1,  # Đưa xuống hàng riêng để tránh bấm nhầm
        )

    async def callback(self, interaction: discord.Interaction):
        view: HorrorVoteView = self.view
        if not view or view.is_locked:
            await interaction.response.send_message("⚠️ Biểu quyết này đã được chốt trước đó!", ephemeral=True)
            return

        # Kiểm tra quyền: Chỉ Admin, Manage Channels hoặc chính Quản trò (Host) mới được chốt sớm
        user = interaction.user
        is_host = user.id == view.session.host.id
        is_admin = False
        if isinstance(user, discord.Member):
            is_admin = user.guild_permissions.administrator or user.guild_permissions.manage_channels

        if not (is_host or is_admin):
            await interaction.response.send_message(
                f"⛔ **Từ chối quyền hạn!**\nChỉ Quản trò (<@{view.session.host.id}>) hoặc Admin mới có quyền chốt phiếu sớm.",
                ephemeral=True,
            )
            return

        # Xác nhận thành công và kết thúc vote sớm
        await interaction.response.send_message(
            f"🔒 **{interaction.user.display_name}** đã quyết định chốt phiếu biểu quyết ngay lập tức!",
            ephemeral=False,
        )
        await view.session.trigger_vote_end(reason=f"Chốt sớm bởi {interaction.user.display_name}")


class HorrorVoteView(discord.ui.View):
    def __init__(self, session: "HorrorSession", options: Dict[str, str], duration: int):
        super().__init__(timeout=duration)
        self.session = session
        self.options = options
        self.duration = duration
        self.is_locked = False

        # Khởi tạo các nút lựa chọn phương án
        for key, desc in options.items():
            self.add_item(HorrorVoteButton(option_key=key, option_desc=desc))

        # Khởi tạo nút Chốt Phiếu Ngay màu đỏ
        self.add_item(LockVoteButton())

    async def disable_all(self):
        """Vô hiệu hoá toàn bộ nút khi hết giờ hoặc khi được chốt sớm."""
        self.is_locked = True
        for item in self.children:
            if isinstance(item, discord.ui.Button):
                item.disabled = True

    async def on_timeout(self):
        """Hàm callback được gọi tự động khi hết thời gian timeout của View."""
        if not self.is_locked:
            await self.session.trigger_vote_end(reason="Hết thời gian biểu quyết")

