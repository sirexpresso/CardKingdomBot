from __future__ import annotations

from typing import TYPE_CHECKING, Union

from discord import User, Interaction, ButtonStyle
from discord.ext.commands import Cooldown

from UI.Common import FroggeView, CloseMessageButton, FroggeButton

if TYPE_CHECKING:
    from Classes import BlitzballManager, WrestlingManager
################################################################################

__all__ = ("TCGManagerMenuView",)

################################################################################
class TCGManagerMenuView(FroggeView):

    def __init__(self, owner: User, mgr: Union[BlitzballManager, WrestlingManager]):
        
        super().__init__(owner, mgr)
        
        button_list = [
            ManageCardsButton(),
            ModifyMatchDaysButton(),
            BulkAddCardsButton(),
            AddCardsToUsersButton(),
            RemoveCardsFromUsersButton(),
            SetLogChannelButton(),
            SetLimitedCardsButton(),
            RarityManagerButton(),
            CooldownResetButton(),
            GiveShardsButton(),
            SetJackpotButton(),
            CloseMessageButton()
        ]
        for btn in button_list:
            self.add_item(btn)
        
################################################################################
class ModifyMatchDaysButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            style=ButtonStyle.primary,
            label="Modify Match Days",
            disabled=False,
            row=0
        )
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.set_match_days(interaction)
        await self.view.edit_message_helper(interaction, embed=await self.view.ctx.status())
        
################################################################################
class ManageCardsButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Manage Cards",
            disabled=False,
            row=1
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.card_management_menu(interaction)
        await self.view.edit_message_helper(interaction, embed=await self.view.ctx.status())

################################################################################
class BulkAddCardsButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Add Card(s) to All",
            disabled=False,
            row=1
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.bulk_add_cards(interaction)
        await self.view.edit_message_helper(interaction, embed=await self.view.ctx.status())

################################################################################
class AddCardsToUsersButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Add Card to User",
            disabled=False,
            row=1
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.add_cards_to_user(interaction)
        await self.view.edit_message_helper(interaction, embed=await self.view.ctx.status())

################################################################################
class RemoveCardsFromUsersButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Remove Card From User",
            disabled=False,
            row=1
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.remove_cards_from_user(interaction)
        await self.view.edit_message_helper(interaction, embed=await self.view.ctx.status())

################################################################################
class SetLogChannelButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Set Log Channel",
            disabled=False,
            row=0
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.set_log_channel(interaction)
        await self.view.edit_message_helper(interaction, embed=await self.view.ctx.status())

################################################################################
class SetLimitedCardsButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Set Limited Cards",
            disabled=False,
            row=0
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.limited_cards_menu(interaction)
        await self.view.edit_message_helper(interaction, embed=await self.view.ctx.status())

################################################################################
class RarityManagerButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Set Booster Rarity",
            disabled=False,
            row=0
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.rarity_config_menu(interaction)
        await self.view.edit_message_helper(interaction, embed=await self.view.ctx.status())

################################################################################
class CooldownResetButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Reset Global Cooldown",
            disabled=False,
            row=1
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.cooldown_menu(interaction)
        await self.view.edit_message_helper(interaction, embed=await self.view.ctx.status())

################################################################################
class GiveShardsButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.success,
            label="Give Card Shards ⚡",
            disabled=False,
            row=2
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.give_shards_to_user(interaction)
        await self.view.edit_message_helper(interaction, embed=await self.view.ctx.status())

################################################################################
class SetJackpotButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.success,
            label="🎰 Set Jackpot Card",
            disabled=False,
            row=2
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.set_jackpot(interaction)
        await self.view.edit_message_helper(interaction, embed=await self.view.ctx.status())

################################################################################

