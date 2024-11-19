from __future__ import annotations

from typing import TYPE_CHECKING, List

from discord import Embed, Interaction

from UI.TradingCardGame import BoosterConfigurationMenuView
from .BoosterSlotConfig import BoosterSlotConfig
from Classes.Errors import MaxItemsReached
from UI.Common import FroggeSelectView

from Utilities import Utilities as U

if TYPE_CHECKING:
    from Classes import CollectionManager, CWTBot
################################################################################

__all__ = ("BoosterConfiguration", )

################################################################################
class BoosterConfiguration:

    __slots__ = (
        "_mgr",
        "_configs"
    )

    MAX_SLOTS = 25

################################################################################
    def __init__(self, mgr: CollectionManager) -> None:

        self._mgr: CollectionManager = mgr
        self._configs: List[BoosterSlotConfig] = []

################################################################################
    @property
    def bot(self):
        return self._mgr.bot

################################################################################
    @property
    def card_configs(self) -> List[BoosterSlotConfig]:

        self._configs.sort(key=lambda x: x.order)
        return self._configs

################################################################################
    def status(self) -> Embed:

        return U.make_embed(
            title="__Booster Pack Configuration Menu__",
            description=f"Configured Pack Slots: **{len(self._configs)}**",
            fields=[c.field() for c in self.card_configs]
        )

################################################################################
    async def menu(self, interaction: Interaction) -> None:

        embed = self.status()
        view = BoosterConfigurationMenuView(interaction.user, self)

        await interaction.respond(embed=embed, view=view)
        await view.wait()

################################################################################
    async def add_slot(self, interaction: Interaction) -> None:

        if len(self._configs) >= self.MAX_SLOTS:
            error = MaxItemsReached("BoosterSlotConfig", self.MAX_SLOTS)
            await interaction.respond(embed=error)
            return

        new_slot = BoosterSlotConfig.new(self)
        self._configs.append(new_slot)
        await new_slot.menu(interaction)

################################################################################
    async def remove_slot(self, interaction: Interaction) -> None:
        # prompt = U.make_embed(
        #     title="Remove Slot",
        #     description="Please Select the Slot.",
        # )
        #
        # options = [w.select_option() for w in self.]
        # view = FroggeSelectView(interaction.user, options)
        #
        # await interaction.respond(view=view, embed=prompt)
        # await view.wait()
        #
        # if not view.complete or view.value is False:
        #     return
        #
        # rarity = self[view.value]
        # await rarity.remove(interaction)
        pass

################################################################################
    async def modify_slot(self, interaction: Interaction) -> None:
        # prompt = U.make_embed(
        #     title="Modify Slot",
        #     description="Please Select the Slot.",
        # )
        #
        # options = [w.select_option() for w in self.]
        # view = FroggeSelectView(interaction.user, options)
        #
        # await interaction.respond(view=view, embed=prompt)
        # await view.wait()
        #
        # if not view.complete or view.value is False:
        #     return
        #   rarity = self[view.value]
        # await rarity.remove(interaction)
        pass

################################################################################
