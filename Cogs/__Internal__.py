from __future__ import annotations

from discord import Cog, Member
from typing import TYPE_CHECKING
from discord.ext import tasks

if TYPE_CHECKING:
    from classes import CWTBot
################################################################################
class Internal(Cog):

    def __init__(self, bot: CWTBot):

        self.bot: CWTBot = bot

################################################################################
    @Cog.listener("on_ready")
    async def load_internals(self) -> None:

        print("Loading internals...")
        await self.bot.load_all()

        print("CWT Bot Online!")

################################################################################
def setup(bot: CWTBot) -> None:

    bot.add_cog(Internal(bot))

################################################################################
