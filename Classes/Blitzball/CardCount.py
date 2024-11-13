from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict

if TYPE_CHECKING:
    from Classes import CardCollection, TradingCard, CWTBot
################################################################################

__all__ = ("CardCount", )

################################################################################
class CardCount:

    __slots__ = (
        "_id",
        "_parent",
        "_card",
        "_qty",
    )

################################################################################
    def __init__(self, parent: CardCollection, _id: int, card: TradingCard, qty: int = 1) -> None:

        self._id: int = _id
        self._parent: CardCollection = parent

        self._card: TradingCard = card
        self._qty: int = qty

################################################################################
    @classmethod
    def new(cls, parent: CardCollection, card: TradingCard, qty: int = 1) -> CardCount:

        new_data = parent.bot.db.insert.card_count(parent.id, card.id, qty)
        return cls(parent, new_data.id, card, qty)

################################################################################
    @classmethod
    def load(cls, parent: CardCollection, data: Dict[str, Any]) -> CardCount:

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
    def card(self) -> TradingCard:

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

        self.bot.db.update.card_count(self)

################################################################################
    def to_dict(self) -> Dict[str, Any]:

        return {
            "quantity": self._qty
        }

################################################################################
    def delete(self) -> None:

        self.bot.db.delete.card_count(self.id)
        self._parent.all_cards.remove(self)

################################################################################

