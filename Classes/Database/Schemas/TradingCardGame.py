from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel
################################################################################

__all__ = (
    "TCGManagerSchema",
    "TradingCardSchema",
    "CardCollectionSchema",
    "CardCountSchema",
    "LimitedManagerSchema",
    "PrizeCardSchema",
    "RarityWeightSchema",
    "BoosterSlotConfigSchema",
    "CardPasswordSchema",
)

################################################################################
class CardPasswordSchema(BaseModel):

    id: int
    indexes: List[int]
    password: str

    class Config:
        from_attributes = True

################################################################################
class CardCountSchema(BaseModel):

    id: int
    card_id: int
    quantity: int

    class Config:
        from_attributes = True

################################################################################
class RarityWeightSchema(BaseModel):

    id: int
    rarity: int
    weight: int

    class Config:
        from_attributes = True

################################################################################
class BoosterSlotConfigSchema(BaseModel):

    id: int
    order: int
    weights: List[RarityWeightSchema]

    class Config:
        from_attributes = True

################################################################################
class CardCollectionSchema(BaseModel):

    id: int
    user_id: int
    pulls: int
    cooldown: Optional[datetime]
    currency: int = 0
    jackpot_claimed_expires_at: Optional[datetime] = None
    cards: List[CardCountSchema]

    class Config:
        from_attributes = True

################################################################################
class TradingCardSchema(BaseModel):

    id: int
    index: int
    name: Optional[str]
    description: Optional[str]
    image: Optional[str]
    rarity: int
    season: int
    team: Optional[int]

    class Config:
        from_attributes = True

################################################################################
class PrizeCardSchema(BaseModel):

    id: int
    season: int
    indexes: List[int]

    class Config:
        from_attributes = True

################################################################################
class LimitedManagerSchema(BaseModel):

    prize_cards: List[PrizeCardSchema]
    passwords: List[CardPasswordSchema]

    class Config:
        from_attributes = True

################################################################################
class TCGManagerSchema(BaseModel):

    match_days: List[int]
    cards: List[TradingCardSchema]
    collections: List[CardCollectionSchema]
    log_channel_id: Optional[int]
    limited_manager: LimitedManagerSchema
    booster_slots: List[BoosterSlotConfigSchema]
    jackpot_card_index: Optional[int] = None
    jackpot_expires_at: Optional[datetime] = None

    class Config:
        from_attributes = True

################################################################################
