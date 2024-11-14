from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, Type

from sqlalchemy.orm.sync import update

from . import Models
from ..Wrestling import WrestlingManager

if TYPE_CHECKING:
    from Classes import *
    from Database import Database
################################################################################

__all__ = ("DatabaseUpdater",)

################################################################################
class DatabaseUpdater:

    __slots__ = (
        "_parent",
    )

################################################################################
    def __init__(self, parent: Database):

        self._parent = parent

################################################################################
    def _update_record(
        self,
        model_class: Type,
        data: Dict[str, Any],
        error_message: str,
        **identifiers: Any
    ) -> None:

        db = self._parent._get_db()

        query = db.query(model_class).filter_by(**identifiers)
        existing = query.first()

        if existing is None:
            raise ValueError(error_message)

        try:
            for key, value in data.items():
                setattr(existing, key, value)
            db.commit()
        except Exception as e:
            db.rollback()
            raise e

################################################################################
    def tcg_manager(self, mgr: BlitzballManager) -> None:

        self._update_record(
            model_class=Models.TCGManagerModel,
            data=mgr.to_dict(),
            error_message=f"TCGManager with ID {mgr.guild_id} not found",
            guild_id=mgr.guild_id,
        )

################################################################################
    def wrestling_tcg_manager(self, mgr: WrestlingManager) -> None:

        self._update_record(
            model_class=Models.TCGManagerModel,
            data=mgr.to_dict(),
            error_message=f"TCGManager with ID {mgr.guild_id} not found",
            guild_id=mgr.guild_id,
        )

################################################################################
    def trading_card(self, card: TradingCard) -> None:

        self._update_record(
            model_class=Models.TradingCardModel,
            data=card.to_dict(),
            error_message=f"TradingCard with ID {card.id} not found",
            id=card.id,
        )

################################################################################
    def card_collection(self, coll: CardCollection) -> None:

        self._update_record(
            model_class=Models.CardCollectionModel,
            data=coll.to_dict(),
            error_message=f"CardCollection with ID {coll.id} not found",
            id=coll.id,
        )

################################################################################
    def card_count(self, cc: CardCount) -> None:

        self._update_record(
            model_class=Models.CardCountModel,
            data=cc.to_dict(),
            error_message=f"CardCount with ID {cc.id} not found",
            id=cc.id,
        )

################################################################################
