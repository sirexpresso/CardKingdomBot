from __future__ import annotations

from typing import TYPE_CHECKING, Union

from discord import User, Interaction, ButtonStyle

from UI.Common import FroggeView, CloseMessageButton, FroggeButton

if TYPE_CHECKING:
    from Classes import TradingCard, WrestlingTradingCard
################################################################################

__all__ = ("TradingCardStatusView",)

################################################################################
class TradingCardStatusView(FroggeView):

    def __init__(self, owner: User, card: Union[TradingCard,WrestlingTradingCard]):
        
        super().__init__(owner, card)
        
        button_list = [
            SetNameButton(),
            SetDescriptionButton(),
            SetImageButton(),
            RemoveImageButton(),
            SetRarityButton(),
            SetSeasonButton(),
            SetIndexButton(),
            CloseMessageButton()
        ]

        if getattr(card, "set_team", None) is not None:
            button_list.append(SetTeamButton())
        else:
            button_list.append(SetFactionButton())

        for btn in button_list:
            self.add_item(btn)

        self.set_button_attributes()
        
################################################################################
class SetNameButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            label="Set Name",
            disabled=False,
            row=0
        )

    def set_attributes(self) -> None:
        self.set_style(self.view.ctx.name)
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.set_name(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())
        
################################################################################
class SetDescriptionButton(FroggeButton):

    def __init__(self):

        super().__init__(
            label="Set Description",
            disabled=False,
            row=0
        )

    def set_attributes(self) -> None:
        self.set_style(self.view.ctx.description)

    async def callback(self, interaction: Interaction):
        await self.view.ctx.set_description(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())

################################################################################
class SetImageButton(FroggeButton):

    def __init__(self):

        super().__init__(
            label="Set Image",
            disabled=False,
            row=0
        )

    def set_attributes(self) -> None:
        self.set_style(self.view.ctx.image)

    async def callback(self, interaction: Interaction):
        await self.view.ctx.set_image(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())

################################################################################
class RemoveImageButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.danger,
            label="Remove Image",
            row=0
        )

    def set_attributes(self) -> None:
        self.disabled = self.view.ctx.image is None

    async def callback(self, interaction: Interaction):
        await self.view.ctx.set_image(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())

################################################################################
class SetRarityButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            style=ButtonStyle.primary,
            label="Set Rarity",
            disabled=False,
            row=1
        )
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.set_rarity(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())
        
################################################################################
class SetSeasonButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            style=ButtonStyle.primary,
            label="Set Season",
            disabled=False,
            row=1
        )
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.set_season(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())
        
################################################################################
class SetIndexButton(FroggeButton):
    
    def __init__(self):
        
        super().__init__(
            style=ButtonStyle.primary,
            label="Set Index",
            disabled=False,
            row=1
        )
        
    async def callback(self, interaction: Interaction):
        await self.view.ctx.set_index(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())
        
################################################################################
class SetFactionButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Set Faction",
            disabled=False,
            row=1
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.set_faction(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())

################################################################################
class SetTeamButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Set Team",
            disabled=False,
            row=1
        )

    async def callback(self, interaction: Interaction):
        await self.view.ctx.set_team(interaction)
        await self.view.edit_message_helper(interaction, embed=self.view.ctx.status())

################################################################################
