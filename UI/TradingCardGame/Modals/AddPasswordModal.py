from __future__ import annotations
from discord.ui import InputText
from discord import InputTextStyle, Interaction
from UI.Common import FroggeModal
################################################################################

__all__ = ("AddPasswordModal",)

################################################################################
class AddPasswordModal(FroggeModal):

    def __init__(self):

        super().__init__(title="Add Limited Password Card")
        
        self.add_item(
            InputText(
                style=InputTextStyle.singleline,
                label="Comma-Separated Indexes",
                placeholder="eg. '26, 42, 69, etc...'",
                max_length=50,
                required=True,
            )
        )

        self.add_item(
            InputText(
                style=InputTextStyle.singleline,
                label="Password",
                placeholder="eg. 'AllegroIsGreat69'",
                required=True,
            )
        )
        
    async def callback(self, interaction: Interaction):
        self.value = (
            [int(idx) for idx in self.children[0].value.split(",")],
            self.children[1].value
        )
        self.complete = True
        
        await self.dummy_response(interaction)
        self.stop()
        
################################################################################
