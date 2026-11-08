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
        self.check_jackpot_expiry.start()

        print("CWT Bot Online!")

################################################################################
    @tasks.loop(time=time(hour=5, minute=0, second=0))  # 1:00 AM EST

    async def check_collection_cooldowns(self) -> None:

        for guild in self.bot._guild_mgr.fguilds:
            print(f"Checking collection cooldowns for {guild.parent.name}...")
            guild.blitzball_manager._global_reset()
            guild.wrestling_manager._global_reset()

################################################################################
    @tasks.loop(time=time(hour=5, minute=0, second=0))  # 1:00 AM EST

    async def check_jackpot_expiry(self) -> None:

        for guild in self.bot._guild_mgr.fguilds:
            crw = guild.wrestling_manager
            if crw.jackpot is None or not crw.jackpot.is_active:
                print(f"Auto-setting CRW jackpot for {guild.parent.name}...")
                await crw.auto_set_jackpot()

            ebl = guild.blitzball_manager
            if ebl.jackpot is None or not ebl.jackpot.is_active:
                print(f"Auto-setting EBL jackpot for {guild.parent.name}...")
                await ebl.auto_set_jackpot()

################################################################################
def setup(bot: CWTBot) -> None:

    bot.add_cog(Internal(bot))

################################################################################
