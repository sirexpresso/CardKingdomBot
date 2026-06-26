from __future__ import annotations

from typing import List, TYPE_CHECKING, Union

from discord import User, Interaction, ButtonStyle
from discord.ext.pages import Page
from discord.ui import View

from Classes.Enums import Season
from UI.Common import FroggeView, CloseMessageButton, FroggeButton, Frogginator

if TYPE_CHECKING:
    from Classes import CardCollection, WrestlingCardCollection
################################################################################

__all__ = ("CardCollectionMenuView",)

################################################################################
class CardCollectionMenuView(FroggeView):

    def __init__(self, owner: User, parent: Union[CardCollection, WrestlingCardCollection]):

        super().__init__(owner, parent)

        self.add_item(StartTradeButton())
        if len(parent.current_trades) > 0:
            self.add_item(CompleteTradeButton())
        self.add_item(DisplayCardButton())
        self.add_item(CardShopButton())

################################################################################
class StartTradeButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            style=ButtonStyle.primary,
            label="Initiate Trade",
            disabled=False,
            row=0
        )
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.initiate_trade(interaction)

################################################################################
class CompleteTradeButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Complete Trade",
            disabled=False,
            row=0
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.complete_trade(interaction)

################################################################################
class DisplayCardButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Display Card",
            disabled=False,
            row=0
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.display_card(interaction)

################################################################################
class CardShopButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.secondary,
            label="Card Shop ⚡",
            disabled=False,
            row=1
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.shop_menu(interaction)

################################################################################
