from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from Classes import BreakdownManager, CardRarity, CWTBot

    pass
################################################################################

__all__ = ("BreakdownRarity", )

################################################################################
class BreakdownRarity:

    __slots__ = (
        "_mgr",
        "_id",
        "_rarity",
        "_quantity",
    )

################################################################################
    def __init__(self, mgr: BreakdownManager, id: int, rarity: CardRarity, quantity: int) -> None:

        self._mgr: BreakdownManager = mgr
        self._id: int = id
        if isinstance(rarity, int):
            rarity = CardRarity(rarity)
        self._rarity: CardRarity = rarity
        self._quantity: int = quantity

################################################################################
    @classmethod
    def new(cls, mgr: BreakdownManager, rarity: CardRarity, quantity: int) -> BreakdownRarity:

        new_data = mgr.bot.db.insert.breakdown_rarity(mgr._parent.guild_id, rarity.value, quantity)
        return cls(mgr, **new_data)

################################################################################
    @property
    def bot(self)->CWTBot:
        return self._mgr.bot
################################################################################
    @property
    def rarity(self) -> CardRarity:

        return self._rarity
################################################################################
    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, quantity: int) -> None:
        self._quantity = quantity
        self.update()

################################################################################
    def update(self) -> None:

        self.bot.db.update.breakdown_rarity(self)

################################################################################
    def to_dict(self) -> dict[str, Any]:

        return {
            "quantity" : self.quantity,
        }

################################################################################
