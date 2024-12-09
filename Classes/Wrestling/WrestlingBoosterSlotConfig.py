from __future__ import annotations

import random

from typing import TYPE_CHECKING, List, TypeVar, Type, Optional, Dict, Any

from discord import EmbedField, Embed, Interaction, SelectOption

from Classes.Wrestling.WrestlingRarityWeight import WrestlingRarityWeight
from UI.TradingCardGame import BoosterSlotConfigStatusView
from Utilities import Utilities as U
from Classes.Enums import CardRarity
from UI.Common import FroggeSelectView, ConfirmCancelView

if TYPE_CHECKING:
    from Classes.Wrestling import WrestlingBoosterConfiguration, CWTBot, WrestlingCardManager, WrestlingTradingCard
################################################################################

__all__ = ("WrestlingBoosterSlotConfig",)

BSC = TypeVar("BSC", bound="BoosterSlotConfig")

################################################################################
class WrestlingBoosterSlotConfig:

    __slots__ = (
        "_id",
        "_parent",
        "_order",
        "_weights",
    )

################################################################################
    def __init__(self, parent: WrestlingBoosterConfiguration, _id: int, **kwargs) -> None:

        self._id: int = _id
        self._parent: WrestlingBoosterConfiguration = parent

        self._order: int = kwargs.pop("order")
        self._weights: List[WrestlingRarityWeight] = kwargs.get("weights", [])

################################################################################
    @classmethod
    def new(cls: Type[BSC], parent: WrestlingBoosterConfiguration) -> BSC:

        new_data = parent.bot.db.insert.wrestling_booster_slot_config(parent.guild_id)
        return cls(parent, new_data.id, order=new_data.order)

################################################################################
    @classmethod
    def load(cls: Type[BSC], parent: WrestlingBoosterConfiguration, data: Dict[str, Any]):
        self: BSC = cls.__new__(cls)

        self._id = data["id"]
        self._parent = parent
        self._order = data["order"]
        self._weights = [WrestlingRarityWeight.load(self, w) for w in data["weights"]]

        return self

################################################################################
    def __eq__(self, other: WrestlingRarityWeight) -> bool:
        return self.id == other.id

################################################################################
    def __getitem__(self, weight_id: int) -> Optional[WrestlingRarityWeight]:
        return next((w for w in self.weights if w.id == int(weight_id)), None)

################################################################################
    @property
    def bot(self):
        return self._parent.bot

################################################################################
    @property
    def id(self) -> int:
        return self._id

################################################################################
    @property
    def card_manager(self) -> WrestlingCardManager:
        return self._parent._mgr.card_manager

################################################################################
    @property
    def order(self) -> int:
        return self._order

################################################################################
    @property
    def weights(self) -> List[WrestlingRarityWeight]:
        self._weights.sort(key=lambda x: x.rarity.value)
        return self._weights

################################################################################
    def field(self) -> EmbedField:

        weight_total = sum(w.weight for w in self._weights)
        rarity_list = ""

        for weight in self.weights:
            rarity_list += (
                f"**{weight.rarity.proper_name}** - [`{((weight.weight / weight_total) * 100):.1f}%`]\n"
            )
        if not rarity_list:
            rarity_list = f"No Rarities Assigned"

        return EmbedField(
            name=f"__Pack Slot #{self.order + 1}__",
            value=f"{rarity_list}",
            inline=True
        )

################################################################################
    def status(self) -> Embed:

        return U.make_embed(
            title=f"Booster Card Configuration",
            fields=[self.field()],
        )

################################################################################
    async def menu(self, interaction: Interaction) -> None:

        embed = self.status()
        view = BoosterSlotConfigStatusView(interaction.user, self)

        await interaction.respond(embed=embed, view=view)
        await view.wait()

################################################################################
    async def add_rarity(self, interaction: Interaction) -> None:

        exclusions = [w.rarity.value for w in self.weights]
        options = [o for o in CardRarity.select_options() if int(o.value) not in exclusions]

        prompt = U.make_embed(
            title="Add Rarity",
            description=f"Select Rarities for Card Slot",
        )
        view = FroggeSelectView(interaction.user, options, multi_select=True)

        await interaction.respond(view=view, embed=prompt)
        await view.wait()

        if not view.complete or view.value is False:
            return

        for value in view.value:
            rarity = WrestlingRarityWeight.new(self, CardRarity(int(value)))
            self.weights.append(rarity)

################################################################################
    async def remove_rarity(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="Remove Rarity",
            description="Please Select the Rarity.",
        )

        options = [w.select_option() for w in self.weights]
        view = FroggeSelectView(interaction.user, options)

        await interaction.respond(view=view, embed=prompt)
        await view.wait()

        if not view.complete or view.value is False:
            return

        rarity = self[view.value]
        await rarity.remove(interaction)

################################################################################
    async def modify_rarity(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="Modify Rarity",
            description="Please Select the Rarity.",
        )

        options = [w.select_option() for w in self.weights]
        view = FroggeSelectView(interaction.user, options, return_interaction=True)

        await interaction.respond(view=view, embed=prompt)
        await view.wait()

        if not view.complete or view.value is False:
            return

        rarity_id, inter = view.value
        rarity = self[rarity_id]
        await rarity.set_weight(inter)

################################################################################
    def select_option(self) -> SelectOption:

        return SelectOption(label=f"Slot #{self.order + 1}", value=str(self.id))

################################################################################
    async def remove(self, interaction: Interaction) -> None:
        prompt = U.make_embed(
            title="Remove this Slot",
            description="are you sure you want to remove this Slot?"
        )
        view = ConfirmCancelView(interaction.user)
        await interaction.respond(view=view, embed=prompt)
        await view.wait()

        if not view.complete or view.value is False:
            return
        self.delete()

################################################################################
    def delete(self):

        self.bot.db.delete.wrestling_booster_slot_config(self.id)
        self._parent._configs.remove(self)

################################################################################
    def getrandomcard(self, card_list: List[WrestlingTradingCard]) -> Optional[WrestlingTradingCard]:

        allowed_rarity = [w.rarity for w in self.weights]
        allowed = [c for c in card_list if c.rarity in allowed_rarity]

        if not allowed:
            print(f"You've allowed a rarity that has no cards")
            return

        rarity_weights = {w.rarity: w.weight for w in self.weights}
        cards = []
        weights = []

        for card in allowed:
            cards.append(card)
            weights.append(rarity_weights[card.rarity])

        return random.choices(cards, weights=weights, k=1)[0]

################################################################################