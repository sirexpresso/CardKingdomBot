from __future__ import annotations

from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from Classes import BoosterConfiguration
################################################################################

__all__ = ("BoosterSlotConfig",)

################################################################################
class BoosterSlotConfig:

    __slots__ = (
        "_id",
        "_parent",
        "_order",
        "_weights",
    )

################################################################################
    def __init__(self, parent: BoosterConfiguration, _id: int, **kwargs) -> None:

        self._id: int = _id
        self._parent: BoosterConfiguration = parent

        self._order: int = kwargs.pop("order")
        self._weights: List[RarityWeight] = kwargs.get("weights", [])

################################################################################
