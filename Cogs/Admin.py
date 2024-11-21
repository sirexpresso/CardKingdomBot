import os
from typing import TYPE_CHECKING

from discord import (
    ApplicationContext,
    Cog,
    Option,
    SlashCommandOptionType,
    SlashCommandGroup,
    InteractionContextType,
    Interaction
)
from dotenv import load_dotenv

from UI.Common import BasicTextModal

if TYPE_CHECKING:
    from Classes import CWTBot
################################################################################


################################################################################
class Admin(Cog):
    
    def __init__(self, bot: "CWTBot"):
        
        self.bot: "CWTBot" = bot

        load_dotenv()
        self._admin_password = os.getenv("ADMIN_PASSWORD")
        
################################################################################
        
    admin = SlashCommandGroup(
        name="admin",
        description="Administrative commands for bot configuration.",
        contexts=[InteractionContextType.guild]
    )
    
################################################################################
    @admin.command(
        name="blitzball",
        description="Manage the Blitzball card module."
    )
    async def blitzball_menu(self, ctx: ApplicationContext) -> None:

        if not await self._admin_login(ctx.interaction):
            return

        guild = self.bot[ctx.guild_id]
        await guild.blitzball_manager.menu(ctx.interaction)

################################################################################
    @admin.command(
        name="wrestling",
        description="Manage the Wrestling module."
    )
    async def wrestling_menu(self, ctx: ApplicationContext) -> None:

        if not await self._admin_login(ctx.interaction):
            return

        guild = self.bot[ctx.guild_id]
        await guild.wrestling_manager.menu(ctx.interaction)

################################################################################
    async def _admin_login(self, interaction: Interaction) -> bool:

        modal = BasicTextModal(
            title="Administrator Login",
            attribute="Password",
        )

        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return False

        if not modal.value == self._admin_password:
            await interaction.respond("Invalid password.", ephemeral=True)
            return False

        return True

################################################################################
def setup(bot: "CWTBot") -> None:
    
    bot.add_cog(Admin(bot))

################################################################################
