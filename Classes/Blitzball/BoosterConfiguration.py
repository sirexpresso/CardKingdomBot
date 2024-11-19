from __future__ import annotations

from typing import TYPE_CHECKING, List

from discord import Embed, Interaction

from UI.TradingCardGame import BoosterConfigurationMenuView
from .BoosterSlotConfig import BoosterSlotConfig

if TYPE_CHECKING:
    from Classes import CollectionManager, CWTBot
################################################################################

__all__ = ("BoosterConfiguration", )

################################################################################
class BoosterConfiguration:

    __slots__ = (
        "_mgr",
        "_configs"
    )

    MAX_SLOTS = 25

################################################################################
    def __init__(self, mgr: CollectionManager) -> None:

        self._mgr: CollectionManager = mgr
        self._configs: List[BoosterSlotConfig] = []

################################################################################
