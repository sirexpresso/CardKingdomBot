from __future__ import annotations

from typing import TYPE_CHECKING, List, Dict, Any

from sqlalchemy.orm import selectinload

from .Models import *
from .Schemas import *
from .Schemas.Guild import BreakdownManagerSchema, BreakdownRaritySchema
from .Schemas.TradingCardGame import LimitedManagerSchema, PrizeCardSchema

if TYPE_CHECKING:
    from Database import Database
################################################################################

__all__ = ("DatabaseLoader",)

################################################################################
class DatabaseLoader:

    __slots__ = (
        "_parent",
    )

################################################################################
    def __init__(self, parent: Database):

        self._parent = parent

################################################################################
    def load_all(self) -> List[Dict[str, Any]]:

        with self._parent._get_db() as db:
            try:
                guilds = db.query(GuildIDModel).options(
                    selectinload(GuildIDModel.card_manager).selectinload(TCGManagerModel.cards),
                    selectinload(GuildIDModel.card_manager).selectinload(TCGManagerModel.prize_cards),
                    selectinload(GuildIDModel.card_manager).selectinload(TCGManagerModel.collections).selectinload(CardCollectionModel.cards),
                    selectinload(GuildIDModel.wrestling_tcg_manager).selectinload(WrestlingTCGManagerModel.cards),
                    selectinload(GuildIDModel.wrestling_tcg_manager).selectinload(WrestlingTCGManagerModel.collections).selectinload(WrestlingCardCollectionModel.cards),
                    selectinload(GuildIDModel.card_manager).selectinload(TCGManagerModel.booster_slots).selectinload(BoosterSlotConfigModel.rarity_weights),
                    selectinload(GuildIDModel.wrestling_tcg_manager).selectinload(WrestlingTCGManagerModel.wrestling_prize_cards),
                    selectinload(GuildIDModel.wrestling_tcg_manager).selectinload(WrestlingTCGManagerModel.booster_slots).selectinload(WrestlingBoosterSlotConfigModel.rarity_weights),
                    selectinload(GuildIDModel.card_manager).selectinload(TCGManagerModel.passwords),
                    selectinload(GuildIDModel.wrestling_tcg_manager).selectinload(WrestlingTCGManagerModel.passwords),
                    selectinload(GuildIDModel.breakdown_rarities)
                ).all()
            except Exception as e:
                print(e)
                return MasterResponseSchema(root=[]).model_dump()

            guild_datas = []
            for guild in guilds:
                guild_datas.append(
                    TopLevelGuildSchema(
                        id=guild.guild_id,
                        data=GuildDataSchema(
                            tcg_manager=TCGManagerSchema(
                                match_days=guild.card_manager.match_days,
                                log_channel_id=guild.card_manager.log_channel_id,
                                jackpot_card_index=guild.card_manager.jackpot_card_index,
                                jackpot_expires_at=guild.card_manager.jackpot_expires_at,
                                cards=[TradingCardSchema.model_validate(card) for card in guild.card_manager.cards],
                                limited_manager=LimitedManagerSchema(
                                    prize_cards=[PrizeCardSchema.model_validate(card) for card in guild.card_manager.prize_cards],
                                    passwords=[CardPasswordSchema.model_validate(password) for password in guild.card_manager.passwords],
                                ),
                                booster_slots=[
                                    BoosterSlotConfigSchema(
                                        id=slot.id,
                                        order=slot.order,
                                        weights=[RarityWeightSchema.model_validate(weight) for weight in slot.rarity_weights],
                                    )
                                    for slot in guild.card_manager.booster_slots
                                ],
                                collections=[
                                    CardCollectionSchema(
                                        id=collection.id,
                                        user_id=collection.user_id,
                                        pulls=collection.pulls,
                                        cooldown=collection.cooldown,
                                        currency=collection.currency,
                                        jackpot_claimed_expires_at=collection.jackpot_claimed_expires_at,
                                        cards=[
                                            CardCountSchema(
                                                id=card.id,
                                                card_id=card.card_id,
                                                quantity=card.quantity,
                                            )
                                            for card in collection.cards
                                        ],
                                    )
                                    for collection in guild.card_manager.collections
                                ],
                            ),
                            wrestling_manager=WrestlingManagerSchema(
                                match_days=guild.wrestling_tcg_manager.match_days,
                                log_channel_id=guild.wrestling_tcg_manager.log_channel_id,
                                jackpot_card_index=guild.wrestling_tcg_manager.jackpot_card_index,
                                jackpot_expires_at=guild.wrestling_tcg_manager.jackpot_expires_at,
                                cards=[WrestlingTradingCardSchema.model_validate(card) for card in guild.wrestling_tcg_manager.cards],
                                wrestling_limited_manager=WrestlingLimitedManagerSchema(
                                    wrestling_prize_cards=[WrestlingPrizeCardSchema.model_validate(card)
                                                           for card in guild.wrestling_tcg_manager.wrestling_prize_cards],
                                    passwords=[WrestlingCardPasswordSchema.model_validate(password) for password in guild.wrestling_tcg_manager.passwords],
                                ),
                                booster_slots=[
                                    WrestlingBoosterSlotConfigSchema(
                                        id=slot.id,
                                        order=slot.order,
                                        weights=[WrestlingRarityWeightSchema.model_validate(weight) for weight in slot.rarity_weights],
                                    )
                                    for slot in guild.wrestling_tcg_manager.booster_slots
                                ],
                                collections=[
                                    CardCollectionSchema(
                                        id=collection.id,
                                        user_id=collection.user_id,
                                        pulls=collection.pulls,
                                        cooldown=collection.cooldown,
                                        currency=collection.currency,
                                        jackpot_claimed_expires_at=collection.jackpot_claimed_expires_at,
                                        cards=[
                                            CardCountSchema(
                                                id=card.id,
                                                card_id=card.card_id,
                                                quantity=card.quantity,
                                            )
                                            for card in collection.cards
                                        ],
                                    )
                                    for collection in guild.wrestling_tcg_manager.collections
                                ],
                            ),
                            breakdown_manager=BreakdownManagerSchema(
                                rarities=[BreakdownRaritySchema.model_validate(rarity)for rarity in guild.breakdown_rarities],
                            )
                        )
                    )
                )

            ret = MasterResponseSchema(root=guild_datas).model_dump()
            print(ret)
            return ret

################################################################################
