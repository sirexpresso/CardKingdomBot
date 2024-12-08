from tkinter.font import names
from typing import TYPE_CHECKING

from discord import (
    ApplicationContext,
    Cog,
    User,
    slash_command,
    user_command,
    Option,
    SlashCommandOptionType,
    OptionChoice
)

if TYPE_CHECKING:
    from Classes import CWTBot
################################################################################
class General(Cog):
    
    def __init__(self, bot: "CWTBot"):
        
        self.bot: "CWTBot" = bot

################################################################################
    @slash_command(
        name="eblbooster",
        description="Open a booster pack of 5 cards!",
    )
    async def blitzball_booster(self, ctx: ApplicationContext) -> None:

        guild = self.bot[ctx.guild_id]
        await guild.blitzball_manager.booster(ctx.interaction)

################################################################################
    @slash_command(
        name="crwbooster",
        description="Open a booster pack of 5 cards!",
    )
    async def wrestling_booster(self, ctx: ApplicationContext) -> None:

        guild = self.bot[ctx.guild_id]
        await guild.wrestling_manager.booster(ctx.interaction)

################################################################################
    @slash_command(
        name="eblcollection",
        description="View your Blitzball card collection.",
    )
    async def blitzball_collection(self, ctx: ApplicationContext) -> None:

        guild = self.bot[ctx.guild_id]
        await guild.blitzball_manager.user_collection_menu(ctx.interaction)

################################################################################
    @slash_command(
        name="crwcollection",
        description="View your Wrestling card collection.",
    )
    async def wrestling_collection(self, ctx: ApplicationContext) -> None:

        guild = self.bot[ctx.guild_id]
        await guild.wrestling_manager.user_collection_menu(ctx.interaction)

################################################################################
    @slash_command(
        name="display",
        description="View your Blitzball card collection with pictures!",
    )
    async def blitzball_display(
        self,
        ctx: ApplicationContext,
        card_id: Option(
            SlashCommandOptionType.integer,
            name="card_id",
            description="The ID of the card to display.",
            max_value=9999,
            required=True
        )
    ) -> None:

        guild = self.bot[ctx.guild_id]
        await guild.blitzball_manager.display_card(ctx.interaction, card_id)

################################################################################
    @slash_command(
        name="completionist",
        description="Check if you have a complete set of EBL/CRW cards!",
    )
    async def completionist(self, ctx: ApplicationContext) -> None:

        guild = self.bot[ctx.guild_id]
        await guild.check_completion_menu(ctx.interaction)

################################################################################
    @slash_command(
        name="password",
        description="Enter a super secret card password!",
    )
    async def enter_password(
        self,
        ctx: ApplicationContext,
        pw: Option(
            SlashCommandOptionType.string,
            name="password",
            description="The password to redeem.",
            required=True
        )
    ) -> None:

        guild = self.bot[ctx.guild_id]
        await guild.blitzball_manager.enter_password(ctx.interaction, pw)

################################################################################
def setup(bot: "CWTBot") -> None:
    
    bot.add_cog(General(bot))
                
################################################################################
    