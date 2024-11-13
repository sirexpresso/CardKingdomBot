from __future__ import annotations

from typing import TYPE_CHECKING, List

from .BoosterSlotConfig import BoosterSlotConfig

if TYPE_CHECKING:
    from Classes import CollectionManager
################################################################################

__all__ = ("BoosterConfiguration", )

################################################################################
class BoosterConfiguration:

    __slots__ = (
        "_mgr",
        "_configs"
    )

################################################################################
    def __init__(self, mgr: CollectionManager) -> None:

        self._mgr: CollectionManager = mgr
        self._configs: List[BoosterSlotConfig] = []

################################################################################
