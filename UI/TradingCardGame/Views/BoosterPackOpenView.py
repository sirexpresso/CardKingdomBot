from __future__ import annotations

from discord import User, Interaction, ButtonStyle

from Classes.Enums import Season
from UI.Common import FroggeView, CloseMessageButton, FroggeButton
################################################################################

__all__ = ("BoosterPackOpenView",)

################################################################################
class BoosterPackOpenView(FroggeView):

    def __init__(self, owner: User):
        
        super().__init__(owner, None)
        
        button_list = [
            SeasonOneButton(),
            SeasonTwoButton(),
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
        self.view.value = Season.Season_One, interaction
        self.view.complete = True

        await self.view.stop()  # type: ignore
        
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
        self.view.value = Season.Season_Two, interaction
        self.view.complete = True

        await self.view.stop()  # type: ignore
        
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
        self.view.value = Season.Season_Mixed, interaction
        self.view.complete = True

        await self.view.stop()  # type: ignore
        
################################################################################
