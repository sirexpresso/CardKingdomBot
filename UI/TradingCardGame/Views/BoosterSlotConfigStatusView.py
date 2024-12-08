from __future__ import annotations

from typing import TYPE_CHECKING, Union

from discord import User, Interaction, ButtonStyle

from UI.Common import FroggeView, CloseMessageButton, FroggeButton

if TYPE_CHECKING:
    from Classes import BoosterSlotConfig
    from Classes.Wrestling import WrestlingBoosterSlotConfig
################################################################################

__all__ = ("BoosterSlotConfigStatusView",)

################################################################################
class BoosterSlotConfigStatusView(FroggeView):

    def __init__(self, owner: User, cfg: Union[BoosterSlotConfig,WrestlingBoosterSlotConfig]):
        
        super().__init__(owner, cfg)
        
        button_list = [
            AddRarityButton(),
            ModifyRarityButton(),
            RemoveRarityButton(),
            CloseMessageButton()
        ]
        for btn in button_list:
            self.add_item(btn)
        
################################################################################
class AddRarityButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.success,
            label="Add Rarity",
            disabled=False,
            row=0
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.add_rarity(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())

################################################################################
class ModifyRarityButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            style=ButtonStyle.primary,
            label="Modify Rarity",
            disabled=False,
            row=0
        )
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.modify_rarity(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())
        
################################################################################
class RemoveRarityButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.danger,
            label="Remove Rarity",
            disabled=False,
            row=0
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.remove_rarity(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())

################################################################################
