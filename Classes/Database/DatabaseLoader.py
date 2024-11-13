from __future__ import annotations

from typing import TYPE_CHECKING, List, Dict, Any
from sqlalchemy.orm import selectinload

from .Models import *
from .Schemas import *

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

        try:
            db = self._parent._get_db()
            guilds = db.query(GuildIDModel).options(
                selectinload(GuildIDModel.card_manager).selectinload(TCGManagerModel.cards),
                selectinload(GuildIDModel.card_manager).selectinload(TCGManagerModel.collections).selectinload(CardCollectionModel.cards),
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
                            cards=[TradingCardSchema.model_validate(card) for card in guild.card_manager.cards],
                            collections=[
                                CardCollectionSchema(
                                    id=collection.id,
                                    user_id=collection.user_id,
                                    pulls=collection.pulls,
                                    cooldown=collection.cooldown,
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
                        )
                    )
                )
            )

        ret = MasterResponseSchema(root=guild_datas).model_dump()
        print(ret)
        return ret

################################################################################
