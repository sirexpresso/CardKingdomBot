from __future__ import annotations

from datetime import time
from discord import Cog, Member
from typing import TYPE_CHECKING
from discord.ext import tasks

if TYPE_CHECKING:
    from Classes import CWTBot
################################################################################
class Internal(Cog):

    def __init__(self, bot: CWTBot):

        self.bot: CWTBot = bot

################################################################################
    @Cog.listener("on_ready")
    async def load_internals(self) -> None:

        print("Loading internals...")
        await self.bot.load_all()

        print("Starting Tasks...")
        self.check_collection_cooldowns.start()

        print("CWT Bot Online!")

################################################################################
    @tasks.loop(time=time(hour=11, minute=0, second=0))  # 7:00 AM EST
    # @tasks.loop(count=1)
    async def check_collection_cooldowns(self) -> None:

        for guild in self.bot._guild_mgr.fguilds:
            print(f"Checking collection cooldowns for {guild.parent.name}...")
            guild.blitzball_manager.check_cooldowns()
            # guild.wrestling_manager.check_cooldowns()

################################################################################
def setup(bot: CWTBot) -> None:

    bot.add_cog(Internal(bot))

################################################################################
