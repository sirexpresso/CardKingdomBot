from __future__ import annotations

from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from Classes.Wrestling import WrestlingCollectionManager, WrestlingBoosterSlotConfig
################################################################################

__all__ = ("WrestlingBoosterConfiguration", )

################################################################################
class WrestlingBoosterConfiguration:

    __slots__ = (
        "_mgr",
        "_configs"
    )

################################################################################
    def __init__(self, mgr: WrestlingCollectionManager) -> None:

        self._mgr: WrestlingCollectionManager = mgr
        self._configs: List[WrestlingBoosterSlotConfig] = []

################################################################################
