from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Dict, Any, Optional

from Utilities import chicago_now

if TYPE_CHECKING:
    pass
################################################################################

__all__ = ("JackpotCard",)

################################################################################
class JackpotCard:

    __slots__ = (
        "_card_index",
        "_expires_at",
    )

    BONUS = 500

################################################################################
    def __init__(self, card_index: int, expires_at: datetime) -> None:

        self._card_index: int = card_index
        self._expires_at: datetime = expires_at

################################################################################
    @property
    def card_index(self) -> int:

        return self._card_index

################################################################################
    @property
    def expires_at(self) -> datetime:

        return self._expires_at

################################################################################
    @property
    def bonus(self) -> int:

        return self.BONUS

################################################################################
    @property
    def is_active(self) -> bool:

        return self._expires_at > chicago_now()

################################################################################
    def to_dict(self) -> Dict[str, Any]:

        return {
            "jackpot_card_index": self._card_index,
            "jackpot_expires_at": self._expires_at,
        }

################################################################################
