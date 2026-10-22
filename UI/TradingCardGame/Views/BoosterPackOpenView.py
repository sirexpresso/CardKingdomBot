from __future__ import annotations

from typing import TYPE_CHECKING, Union

from discord import User, Interaction, ButtonStyle

from Classes.Enums import Season

from UI.Common import FroggeView, CloseMessageButton, FroggeButton

if TYPE_CHECKING:
    from Classes import BlitzballManager
    from Classes.Wrestling import WrestlingManager
################################################################################

__all__ = ("BoosterPackOpenView",)

################################################################################
class BoosterPackOpenView(FroggeView):

    def __init__(self, owner: User, mgr: Union[BlitzballManager,WrestlingManager]):
        
        super().__init__(owner, mgr)
        
        button_list = [
            SeasonOneButton(),
            SeasonTwoButton(),
            SeasonThreeButton(),
            SeasonFourButton(),
            MixedSeasonsButton(),
            CloseMessageButton()
        ]

        for btn in button_list:
            self.add_item(btn)
        
################################################################################
class SeasonOneButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            style=ButtonStyle.primary,
            label="Season One",
            disabled=False,
            row=0
        )
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.open_pack(interaction, Season.Season_One)

################################################################################
class SeasonTwoButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            style=ButtonStyle.primary,
            label="Season Two",
            disabled=False,
            row=0
        )
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.open_pack(interaction, Season.Season_Two)
        
################################################################################
class SeasonThreeButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Season Three",
            disabled=False,
            row=0
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.open_pack(interaction, Season.Season_Three)

################################################################################
class SeasonFourButton(FroggeButton):
    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Season Four",
            disabled=False,
            row=0
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.open_pack(interaction, Season.Season_Four)

################################################################################
class MixedSeasonsButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            style=ButtonStyle.primary,
            label="Mixed Seasons",
            disabled=False,
            row=0
        )
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.open_pack(interaction, Season.Season_Mixed)
        
################################################################################
