from __future__ import annotations

from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from Classes.Wrestling import WrestlingBoosterConfiguration, WrestlingRarityWeight
################################################################################

__all__ = ("WrestlingBoosterSlotConfig",)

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
