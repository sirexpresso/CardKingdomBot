from __future__ import annotations

from typing import TYPE_CHECKING, Union

from discord import User, Interaction, ButtonStyle

from Classes.Enums import Season
from UI.Common import FroggeView, CloseMessageButton, FroggeButton

if TYPE_CHECKING:
    from Classes import BlitzballManager
    from Classes.Wrestling import WrestlingManager
################################################################################

__all__ = ("CooldownMenuView",)

################################################################################
class CooldownMenuView(FroggeView):

    def __init__(self, owner: User, mgr: Union[BlitzballManager,WrestlingManager]):
        
        super().__init__(owner, mgr)
        
        button_list = [
            GlobalUserButton(),
            SingleUserButton(),
            CloseMessageButton()
        ]

        for btn in button_list:
            self.add_item(btn)
        
################################################################################
class SingleUserButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            style=ButtonStyle.primary,
            label="Single User",
            disabled=False,
            row=0
        )
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.single_cooldown(interaction)

################################################################################
class GlobalUserButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            style=ButtonStyle.primary,
            label="Global User",
            disabled=False,
            row=0
        )
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.global_cooldown(interaction)
        
################################################################################

