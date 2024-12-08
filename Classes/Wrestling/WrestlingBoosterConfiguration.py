from __future__ import annotations

from typing import TYPE_CHECKING, List, Dict, Any, Optional

from discord import Embed, Interaction

from UI.TradingCardGame import BoosterConfigurationMenuView
from .WrestlingBoosterSlotConfig import WrestlingBoosterSlotConfig
from Classes.Errors import MaxItemsReached
from UI.Common import FroggeSelectView

from Utilities import Utilities as U

if TYPE_CHECKING:
    from Classes.Wrestling import WrestlingCollectionManager
################################################################################

__all__ = ("WrestlingBoosterConfiguration", )

################################################################################
class WrestlingBoosterConfiguration:

    __slots__ = (
        "_mgr",
        "_configs"
    )

    MAX_SLOTS = 25

################################################################################
    def __init__(self, mgr: WrestlingCollectionManager) -> None:

        self._mgr: WrestlingCollectionManager = mgr
        self._configs: List[WrestlingBoosterSlotConfig] = []

################################################################################
    def load(self, slotdata: List[Dict[str, Any]]):

        self._configs = [WrestlingBoosterSlotConfig.load(self, data) for data in slotdata]

################################################################################
    def __getitem__(self, slot_id: int) -> Optional[WrestlingBoosterSlotConfig]:

        return next((w for w in self._configs if w.id == int(slot_id)), None)

################################################################################
    @property
    def bot(self):
        return self._mgr.bot

################################################################################
    @property
    def guild_id(self) -> int:

        return self._mgr.guild_id

################################################################################
    @property
    def card_configs(self) -> List[WrestlingBoosterSlotConfig]:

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

        new_slot = WrestlingBoosterSlotConfig.new(self)
        self._configs.append(new_slot)
        await new_slot.menu(interaction)

################################################################################
    async def remove_slot(self, interaction: Interaction) -> None:
        prompt = U.make_embed(
            title="Remove Slot",
            description="Please Select the Slot.",
        )

        options = [w.select_option() for w in self._configs]
        view = FroggeSelectView(interaction.user, options)

        await interaction.respond(view=view, embed=prompt)
        await view.wait()

        if not view.complete or view.value is False:
            return

        slot = self[view.value]
        await slot.remove(interaction)

################################################################################
    async def modify_slot(self, interaction: Interaction) -> None:
        prompt = U.make_embed(
            title="Modify Slot",
            description="Please Select the Slot.",
        )

        options = [w.select_option() for w in self._configs]
        view = FroggeSelectView(interaction.user, options)

        await interaction.respond(view=view, embed=prompt)
        await view.wait()

        if not view.complete or view.value is False:
            return

        slot = self[view.value]
        await slot.menu(interaction)

################################################################################
