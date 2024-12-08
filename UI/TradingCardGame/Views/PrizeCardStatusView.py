from __future__ import annotations

from typing import TYPE_CHECKING, Union

from discord import User, Interaction, ButtonStyle

from Assets import BotEmojis
from UI.Common import FroggeView, CloseMessageButton, FroggeButton

if TYPE_CHECKING:
    from Classes import PrizeCard
    from Classes.Wrestling.WrestlingPrizeCard import WrestlingPrizeCard
################################################################################

__all__ = ("PrizeCardStatusView",)

################################################################################
class PrizeCardStatusView(FroggeView):

    def __init__(self, owner: User, card: Union[PrizeCard, WrestlingPrizeCard]):
        
        super().__init__(owner, card)
        
        button_list = [
            SetIndexesButton(),
            CloseMessageButton()
        ]
        for btn in button_list:
            self.add_item(btn)
        
################################################################################
class SetIndexesButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            style=ButtonStyle.primary,
            label="Set Prize Card Indexes",
            disabled=False,
            row=0
        )
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.set_indexes(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())
        
################################################################################
