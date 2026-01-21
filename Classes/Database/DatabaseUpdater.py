from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, Type

from . import Models

if TYPE_CHECKING:
    from Classes import *
    from Database import Database
    from ..Wrestling import WrestlingManager, WrestlingTradingCard, WrestlingPrizeCard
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

        with self._parent._get_db() as db:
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
            model_class=Models.WrestlingTCGManagerModel,
            data=mgr.to_dict(),
            error_message=f"WrestlingTCGManagerModel with ID {mgr.guild_id} not found",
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
    def wrestling_trading_card(self, card: WrestlingTradingCard) -> None:

        self._update_record(
            model_class=Models.WrestlingTradingCardModel,
            data=card.to_dict(),
            error_message=f"WrestlingTradingCardModel with ID {card.id} not found",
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
    def wrestling_card_collection(self, coll: WrestlingCardCollection) -> None:

        self._update_record(
            model_class=Models.WrestlingCardCollectionModel,
            data=coll.to_dict(),
            error_message=f"WrestlingCardCollectionModel with ID {coll.id} not found",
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
    def wrestling_card_count(self, cc: CardCount) -> None:

        self._update_record(
            model_class=Models.WrestlingCardCountModel,
            data=cc.to_dict(),
            error_message=f"WrestlingCardCountModel with ID {cc.id} not found",
            id=cc.id,
        )

################################################################################
    def prize_card(self, pc: CompletionCard) -> None:

        self._update_record(
            model_class=Models.PrizeCardModel,
            data=pc.to_dict(),
            error_message=f"PrizeCard with ID {pc.id} not found",
            id=pc.id,
        )

################################################################################
    def wrestling_prize_card(self, pc: WrestlingPrizeCard) -> None:

        self._update_record(
            model_class=Models.WrestlingPrizeCardModel,
            data=pc.to_dict(),
            error_message=f"PrizeCard with ID {pc.id} not found",
            id=pc.id,
        )

################################################################################
    def rarity_weight(self, rw: RarityWeight) -> None:

        self._update_record(
            model_class=Models.RarityWeightModel,
            data=rw.to_dict(),
            error_message=f"RarityWeightModel with ID {rw.id} not found",
            id=rw.id,
        )

################################################################################
    def wrestling_rarity_weight(self, rw: RarityWeight) -> None:

        self._update_record(
            model_class=Models.WrestlingRarityWeightModel,
            data=rw.to_dict(),
            error_message=f"WrestlingRarityWeightModel with ID {rw.id} not found",
            id=rw.id,
        )

    def breakdown_rarity(self, br: BreakdownRarity):
        self._update_record(
            model_class=Models.BreakdownRarityModel,
            data=br.to_dict(),
            error_message=f"BreakdownRarityModel with ID {br._id} not found",
            id=br._id,
        )
