"""Cog nạp hệ thống Horror Game từ thư mục độc lập `horror_game/`.
"""

import os
import sys
from discord.ext import commands

# Đảm bảo đường dẫn root luôn nằm trong sys.path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from horror_game.cog import HorrorGameCog, setup

__all__ = ["setup", "HorrorGameCog"]

