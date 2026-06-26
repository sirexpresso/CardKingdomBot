from __future__ import annotations

from typing import TYPE_CHECKING, Dict, Any, Type, TypeVar

if TYPE_CHECKING:
    from .BreakdownManager import BreakdownManager
################################################################################

__all__ = ("BreakdownRarity",)

BR = TypeVar("BR", bound="BreakdownRarity")

################################################################################
class BreakdownRarity:

    __slots__ = (
        "_id",
        "_mgr",
        "_rarity",
        "_quantity",
    )

################################################################################
    def __init__(self, mgr: BreakdownManager, _id: int, **kwargs) -> None:

        self._id: int = _id
        self._mgr: BreakdownManager = mgr
        self._rarity: int = kwargs.get("rarity", 0)
        self._quantity: int = kwargs.get("quantity", 0)

################################################################################
    @classmethod
    def load(cls: Type[BR], mgr: BreakdownManager, data: Dict[str, Any]) -> BR:

        return cls(mgr, data["id"], rarity=data["rarity"], quantity=data["quantity"])

################################################################################
    @property
    def id(self) -> int:

        return self._id

################################################################################
    @property
    def rarity(self) -> int:

        return self._rarity

################################################################################
    @property
    def quantity(self) -> int:

        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:

        self._quantity = value
        self._mgr.bot.db.update.breakdown_rarity(self)

################################################################################
    def to_dict(self) -> Dict[str, Any]:

        return {
            "rarity": self._rarity,
            "quantity": self._quantity,
        }

################################################################################
