from __future__ import annotations

from typing import TYPE_CHECKING



if TYPE_CHECKING:
    from Classes import GuildData
    pass
################################################################################

__all__ = ("BreakdownManager", )

################################################################################
class BreakdownManager:

    __slots__ = (
        "_parent",
        "_rarities",
    )

################################################################################
    def __init__(self, parent: GuildData) -> None:

        self._parent = parent

        pass

################################################################################
    @property
    def bot(self):
        return self._parent.bot

################################################################################
