from __future__ import annotations

from typing import TYPE_CHECKING, Union

from discord import User, Interaction, ButtonStyle

from UI.Common import FroggeView, CloseMessageButton, FroggeButton

if TYPE_CHECKING:
    from Classes import BoosterConfiguration
    from Classes.Wrestling import WrestlingBoosterConfiguration
################################################################################

__all__ = ("BoosterConfigurationMenuView",)

################################################################################
class BoosterConfigurationMenuView(FroggeView):

    def __init__(self, owner: User, cfg: Union[BoosterConfiguration,WrestlingBoosterConfiguration]):
        
        super().__init__(owner, cfg)
        
        button_list = [
            AddSlotButton(),
            ModifySlotButton(),
            RemoveSlotButton(),
            CloseMessageButton()
        ]
        for btn in button_list:
            self.add_item(btn)
        
################################################################################
class AddSlotButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.success,
            label="Add Booster Slot",
            disabled=False,
            row=0
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.add_slot(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())

################################################################################
class ModifySlotButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            style=ButtonStyle.primary,
            label="Modify Booster Slot",
            disabled=False,
            row=0
        )
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.modify_slot(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())
        
################################################################################
class RemoveSlotButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.danger,
            label="Remove Booster Slot",
            disabled=False,
            row=0
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.remove_slot(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())

################################################################################
