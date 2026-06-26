from __future__ import annotations

from typing import TYPE_CHECKING, List, Dict, Any

from .BreakdownRarity import BreakdownRarity

if TYPE_CHECKING:
    from .GuildData import GuildData
    from Classes import CWTBot
################################################################################

__all__ = ("BreakdownManager",)

################################################################################
class BreakdownManager:

    __slots__ = (
        "_guild",
        "_rarities",
    )

################################################################################
    def __init__(self, guild: GuildData) -> None:

        self._guild: GuildData = guild
        self._rarities: List[BreakdownRarity] = []

################################################################################
    def load_all(self, data: List[Dict[str, Any]]) -> None:

        self._rarities = [BreakdownRarity.load(self, r) for r in data]

################################################################################
    @property
    def bot(self) -> CWTBot:

        return self._guild.bot

################################################################################
    @property
    def guild(self) -> GuildData:

        return self._guild

################################################################################
    @property
    def rarities(self) -> List[BreakdownRarity]:

        return self._rarities

################################################################################
