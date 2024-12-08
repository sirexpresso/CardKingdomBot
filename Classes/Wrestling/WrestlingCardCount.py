from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict

from Classes.Wrestling import WrestlingCardCollection

if TYPE_CHECKING:
    from Classes import WrestlingTradingCard, CWTBot
################################################################################

__all__ = ("WrestlingCardCount", )

################################################################################
class WrestlingCardCount:

    __slots__ = (
        "_id",
        "_parent",
        "_card", 
        "_qty",
    )

################################################################################
    def __init__(self, parent: WrestlingCardCollection, _id: int, card: WrestlingTradingCard, qty: int = 1) -> None:

        self._id: int = _id
        self._parent: WrestlingCardCollection = parent

        self._card: WrestlingTradingCard = card
        self._qty: int = qty

################################################################################
    @classmethod
    def new(cls, parent: WrestlingCardCollection, card: WrestlingTradingCard, qty: int = 1) -> CardCount:

        new_data = parent.bot.db.insert.wrestling_card_count(parent.id, card.id, qty)
        return cls(parent, new_data.id, card, qty)

################################################################################
    @classmethod
    def load(cls, parent: WrestlingCardCollection, data: Dict[str, Any]) -> CardCount:

        return cls(
            parent=parent,
            _id=data["id"],
            card=parent._mgr.card_manager[data["card_id"]],
            qty=data["quantity"]
        )

################################################################################
    def __eq__(self, other: CardCount) -> bool:

        return self.id == other.id

################################################################################
    @property
    def bot(self) -> CWTBot:

        return self._parent.bot

################################################################################
    @property
    def id(self) -> int:

        return self._id

################################################################################
    @property
    def card(self) -> WrestlingTradingCard:

        return self._card

################################################################################
    @property
    def qty(self) -> int:

        return self._qty

    @qty.setter
    def qty(self, value: int) -> None:

        self._qty = value
        self.update()

################################################################################
    def update(self) -> None:

        self.bot.db.update.wrestling_card_count(self)

################################################################################
    def to_dict(self) -> Dict[str, Any]:

        return {
            "quantity": self._qty
        }

################################################################################
    def delete(self) -> None:

        self.bot.db.delete.wrestling_card_count(self.id)
        self._parent.all_cards.remove(self)

################################################################################

