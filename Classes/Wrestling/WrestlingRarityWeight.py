from __future__ import annotations

from typing import TYPE_CHECKING, Type, TypeVar, Dict, Any

from discord import Interaction, SelectOption

from Classes.Enums import CardRarity
from UI.Common import BasicNumberModal, ConfirmCancelView
from Utilities import Utilities as U

if TYPE_CHECKING:
    from Classes.Wrestling import WrestlingBoosterSlotConfig, CWTBot
################################################################################

__all__ = ("WrestlingRarityWeight", )

RW = TypeVar("RW", bound="WrestlingRarityWeight")

################################################################################
class WrestlingRarityWeight:

    __slots__ = (
        "_id",
        "_parent",
        "_rarity",
        "_weight",
    )

################################################################################
    def __init__(self, parent: WrestlingBoosterSlotConfig, _id: int, rarity: CardRarity, _weight: int = 1) -> None:

        self._id: int = _id
        self._rarity: CardRarity = rarity
        self._parent: WrestlingBoosterSlotConfig = parent
        self._weight: int = _weight

################################################################################
    @classmethod
    def new(cls: Type[RW], parent: WrestlingBoosterSlotConfig, rarity: CardRarity) -> RW:

        new_data = parent.bot.db.insert.wrestling_rarity_weight(parent.id, rarity.value)
        return cls(parent, new_data.id, rarity)

################################################################################
    def __eq__(self, other: WrestlingRarityWeight) -> bool:
        return self.id == other.id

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
    def weight(self) -> int:

        return self._weight

    @weight.setter
    def weight(self, value: int) -> None:

        self._weight = value
        self.update()

################################################################################
    @property
    def rarity(self) -> CardRarity:

        return self._rarity

################################################################################
    def update(self) -> None:

        self.bot.db.update.wrestling_rarity_weight(self)

################################################################################
    def to_dict(self):

        return {
            "weight": self._weight,
            "rarity": self.rarity.value,
        }

################################################################################
    def delete(self) -> None:

        self.bot.db.delete.wrestling_rarity_weight(self.id)
        self._parent.weights.remove(self)

################################################################################
    def select_option(self):

        return SelectOption(label=self.rarity.proper_name, value=str(self.id))

################################################################################
    async def set_weight(self, interaction: Interaction) -> None:

        modal = BasicNumberModal(
            title="Set Booster Card Rarity Weight",
            attribute=f"Weight",
            cur_val=self.weight
        )
        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        self.weight = modal.value

################################################################################
    async def remove(self, interaction: Interaction) -> None:
        prompt = U.make_embed(
            title="Remove Rarity",
            description="Are you sure you want to remove the Card Slot?",

        )
        view = ConfirmCancelView(interaction.user)
        await interaction.respond(embed=prompt, view=view)
        await view.wait()
        if not view.complete or view.value is False:
            return
        self.delete()

################################################################################
    @classmethod
    def load(cls: Type[RW], parent: WrestlingBoosterSlotConfig, data: Dict[str, Any]):
        self: RW = cls.__new__(cls)
        self._id = data["id"]
        self._parent = parent
        self._weight = data["weight"]
        self._rarity = CardRarity(data["rarity"])

        return self

################################################################################