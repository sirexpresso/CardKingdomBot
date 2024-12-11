from __future__ import annotations

from typing import TYPE_CHECKING, List, Tuple

from .Models import *

if TYPE_CHECKING:
    from Database import Database
################################################################################

__all__ = ("DatabaseInserter", )

################################################################################
class DatabaseInserter:

    __slots__ = (
        "_parent",
    )

################################################################################
    def __init__(self, parent: Database):

        self._parent = parent

################################################################################
    @staticmethod
    def _get_next_sort_order(db, model) -> int:

        query = db.query(model)
        results = query.all()
        results.sort(key=lambda x: x.sort_order)

        current_sort_orders = [field.sort_order for field in results]
        next_order = next((i for i, order in enumerate(current_sort_orders) if i != order), len(current_sort_orders))

        return next_order

################################################################################
    def guild(self, gid: int) -> None:

        with self._parent._get_db() as db:
            query = db.query(GuildIDModel).filter(GuildIDModel.guild_id == gid)
            existing = query.first()

            if existing is not None:
                raise ValueError(f"Guild {gid} already exists in the database.")

            try:
                guild = GuildIDModel(guild_id=gid)
                tcg_mgr = TCGManagerModel(guild_id=gid)
                wcg_mgr = WrestlingTCGManagerModel(guild_id=gid)

                db.add_all([guild, tcg_mgr, wcg_mgr])
                db.commit()
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error creating guild: {str(e)}")

################################################################################
    def trading_card(self, guild_id: int, **kwargs) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                if "index" in kwargs:
                    next_idx = kwargs.pop("index")
                else:
                    query = db.query(TradingCardModel)
                    results = query.all()
                    results.sort(key=lambda x: x.index)

                    current_indices = [field.index for field in results]
                    next_idx = next((i for i, order in enumerate(current_indices) if i != order), len(current_indices))

                card = TradingCardModel(guild_id=guild_id, index=next_idx, team=kwargs.pop("team", 0), **kwargs)
                db.add(card)
                db.commit()
                db.refresh(card)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error adding trading card: {str(e)}")

            return card.id, card.index

################################################################################
    def wrestling_trading_card(self, guild_id: int, **kwargs) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                if "index" in kwargs:
                    next_idx = kwargs.pop("index")
                else:
                    query = db.query(WrestlingTradingCardModel)
                    results = query.all()
                    results.sort(key=lambda x: x.index)

                    current_indices = [field.index for field in results]
                    next_idx = next((i for i, order in enumerate(current_indices) if i != order), len(current_indices))

                card = WrestlingTradingCardModel(guild_id=guild_id, index=next_idx, faction=kwargs.pop("faction", 0), **kwargs)
                db.add(card)
                db.commit()
                db.refresh(card)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error adding trading card: {str(e)}")

            return card.id, card.index

################################################################################
    def card_collection(self, guild_id: int, user_id: int) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                collection = CardCollectionModel(guild_id=guild_id, user_id=user_id)
                db.add(collection)
                db.commit()
                db.refresh(collection)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error creating card collection: {str(e)}")

            return (collection.id, )

################################################################################
    def wrestling_card_collection(self, guild_id: int, user_id: int) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                collection = WrestlingCardCollectionModel(guild_id=guild_id, user_id=user_id)
                db.add(collection)
                db.commit()
                db.refresh(collection)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error creating card collection: {str(e)}")

            return (collection.id, )

################################################################################
    def card_count(self, collection_id: int, card_id: int, quantity: int) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                card_count = CardCountModel(collection_id=collection_id, card_id=card_id, quantity=quantity)
                db.add(card_count)
                db.commit()
                db.refresh(card_count)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error adding card count: {str(e)}")

            return (card_count.id, )

################################################################################
    def wrestling_card_count(self, collection_id: int, card_id: int, quantity: int) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                card_count = WrestlingCardCountModel(collection_id=collection_id, card_id=card_id, quantity=quantity)
                db.add(card_count)
                db.commit()
                db.refresh(card_count)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error adding card count: {str(e)}")

            return (card_count.id, )

################################################################################
    def prize_card(self, guild_id: int, season: int) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                prize_card = PrizeCardModel(guild_id=guild_id, season=season)
                db.add(prize_card)
                db.commit()
                db.refresh(prize_card)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error creating prize card: {str(e)}")

            return (prize_card.id, )

################################################################################
    def wrestling_prize_card(self, guild_id: int, season: int) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                prize_card = WrestlingPrizeCardModel(guild_id=guild_id, season=season)
                db.add(prize_card)
                db.commit()
                db.refresh(prize_card)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error creating prize card: {str(e)}")

            return (prize_card.id, )

################################################################################
    def booster_slot_config(self, guild_id: int) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                query = db.query(BoosterSlotConfigModel).filter_by(guild_id=guild_id)
                results = query.all()
                results.sort(key=lambda x: x.order)

                current_indices = [field.order for field in results]
                next_idx = next((i for i, order in enumerate(current_indices) if i != order), len(current_indices))

                slot_config = BoosterSlotConfigModel(guild_id=guild_id, order=next_idx)
                db.add(slot_config)
                db.commit()
                db.refresh(slot_config)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error creating Booster Slot: {str(e)}")

            return slot_config.id, slot_config.order

################################################################################
    def wrestling_booster_slot_config(self, guild_id: int) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                query = db.query(WrestlingBoosterSlotConfigModel).filter_by(guild_id=guild_id)
                results = query.all()
                results.sort(key=lambda x: x.order)

                current_indices = [field.order for field in results]
                next_idx = next((i for i, order in enumerate(current_indices) if i != order), len(current_indices))

                slot_config = WrestlingBoosterSlotConfigModel(guild_id=guild_id, order=next_idx)
                db.add(slot_config)
                db.commit()
                db.refresh(slot_config)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error creating Booster Slot: {str(e)}")

            return slot_config.id, slot_config.order

################################################################################
    def rarity_weight(self, slot_id: int, rarity: int) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                rarity_weight = RarityWeightModel(slot_id=slot_id, rarity=rarity)
                db.add(rarity_weight)
                db.commit()
                db.refresh(rarity_weight)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error creating Rarity Weight: {str(e)}")

            return (rarity_weight.id, )

################################################################################
    def wrestling_rarity_weight(self, slot_id: int, rarity: int) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                rarity_weight = WrestlingRarityWeightModel(slot_id=slot_id, rarity=rarity)
                db.add(rarity_weight)
                db.commit()
                db.refresh(rarity_weight)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error creating Rarity Weight: {str(e)}")

            return (rarity_weight.id, )

################################################################################
    def card_password(self, guild_id: int, indexes: List[int], password: str) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                card_password = CardPasswordModel(guild_id=guild_id, password=password, indexes=indexes)
                db.add(card_password)
                db.commit()
                db.refresh(card_password)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error creating Card Password: {str(e)}")

            return (card_password.id, )

################################################################################
    def wrestling_card_password(self, guild_id: int, indexes: List[int], password: str) -> Tuple[int, ...]:

        with self._parent._get_db() as db:
            try:
                card_password = WrestlingPasswordModel(guild_id=guild_id, password=password, indexes=indexes)
                db.add(card_password)
                db.commit()
                db.refresh(card_password)
            except Exception as e:
                db.rollback()
                raise ValueError(f"Error creating Card Password: {str(e)}")

            return (card_password.id, )

################################################################################
