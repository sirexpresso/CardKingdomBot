from __future__ import annotations

from typing import TYPE_CHECKING, Any, Type

from . import Models

if TYPE_CHECKING:
    from Database import Database
################################################################################

__all__ = ("DatabaseDeleter",)

################################################################################
class DatabaseDeleter:

    __slots__ = (
        "_parent",
    )

################################################################################
    def __init__(self, parent: Database):

        self._parent = parent

################################################################################
    def _delete_record(self, model_class: Type, identifier: Any, error_message: str) -> None:

        with self._parent._get_db() as db:
            query = db.query(model_class).filter(model_class.id == identifier)  # type: ignore
            existing = query.first()

            if existing is None:
                raise ValueError(error_message)

            try:
                db.delete(existing)
                db.commit()
            except Exception as e:
                db.rollback()
                raise e

################################################################################
    def trading_card(self, card_id: int) -> None:

        self._delete_record(
            model_class=Models.TradingCardModel,
            identifier=card_id,
            error_message=f"TradingCard with ID {card_id} not found",
        )

################################################################################
    def wrestling_trading_card(self, card_id: int) -> None:

        self._delete_record(
            model_class=Models.WrestlingTradingCardModel,
            identifier=card_id,
            error_message=f"WrestlingTradingCardModel with ID {card_id} not found",
        )

################################################################################
    def card_count(self, card_count_id: int) -> None:

        self._delete_record(
            model_class=Models.CardCountModel,
            identifier=card_count_id,
            error_message=f"CardCount with ID {card_count_id} not found",
        )

################################################################################
    def wrestling_card_count(self, card_count_id: int) -> None:

        self._delete_record(
            model_class=Models.WrestlingCardCountModel,
            identifier=card_count_id,
            error_message=f"WrestlingCardCountModel with ID {card_count_id} not found",
        )

################################################################################
    def booster_slot_configs(self, slot_id: int) -> None:

        self._delete_record(
            model_class=Models.BoosterSlotConfigModel,
            identifier=slot_id,
            error_message=f"BoosterSlotConfigModel with ID {slot_id} not found",
        )

################################################################################
    def rarity_weight(self, weight_id: int) -> None:

        self._delete_record(
            model_class=Models.RarityWeightModel,
            identifier=weight_id,
            error_message=f"RarityWeightModel with ID {weight_id} not found",
        )

################################################################################
    def prize_card(self, card_id: int) -> None:

        self._delete_record(
            model_class=Models.PrizeCardModel,
            identifier=card_id,
            error_message=f"PrizeCardModel with ID {card_id} not found",
        )

################################################################################
    def wrestling_prize_card(self, card_id: int) -> None:

        self._delete_record(
            model_class=Models.WrestlingPrizeCardModel,
            identifier=card_id,
            error_message=f"WrestlingPrizeCardModel with ID {card_id} not found",
        )
################################################################################
    def card_password(self, password_id: int) -> None:

        self._delete_record(
            model_class=Models.CardPasswordModel,
            identifier=password_id,
            error_message=f"CardPasswordModel with ID {password_id} not found",
        )

################################################################################
    def wrestling_rarity_weight(self, weight_id: int) -> None:

        self._delete_record(
            model_class=Models.WrestlingRarityWeightModel,
            identifier=weight_id,
            error_message=f"WrestlingRarityWeightModel with ID {weight_id} not found",
        )

################################################################################
    def wrestling_booster_slot_config(self, slot_id: int) -> None:

        self._delete_record(
            model_class=Models.WrestlingBoosterSlotConfigModel,
            identifier=slot_id,
            error_message=f"WrestlingBoosterSlotConfigModel with ID {slot_id} not found",
        )

################################################################################
