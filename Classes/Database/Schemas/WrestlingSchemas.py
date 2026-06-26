from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel
################################################################################

__all__ = (
    "WrestlingManagerSchema",
    "WrestlingTradingCardSchema",
    "CardCollectionSchema",
    "CardCountSchema",
    "WrestlingLimitedManagerSchema",
    "WrestlingPrizeCardSchema",
    "WrestlingBoosterSlotConfigSchema",
    "WrestlingRarityWeightSchema",
    "WrestlingCardPasswordSchema",
)

################################################################################
class WrestlingCardPasswordSchema(BaseModel):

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
class WrestlingRarityWeightSchema(BaseModel):

    id: int
    rarity: int
    weight: int

    class Config:
        from_attributes = True

################################################################################
class WrestlingBoosterSlotConfigSchema(BaseModel):

    id: int
    order: int
    weights: List[WrestlingRarityWeightSchema]

    class Config:
        from_attributes = True

################################################################################
class WrestlingPrizeCardSchema(BaseModel):

    id: int
    season: int
    indexes: List[int]

    class Config:
        from_attributes = True

################################################################################
class WrestlingLimitedManagerSchema(BaseModel):

    wrestling_prize_cards: List[WrestlingPrizeCardSchema]
    passwords: List[WrestlingCardPasswordSchema]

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
class WrestlingTradingCardSchema(BaseModel):

    id: int
    index: int
    name: Optional[str]
    description: Optional[str]
    image: Optional[str]
    rarity: int
    season: int
    faction: Optional[int]

    class Config:
        from_attributes = True

################################################################################
class WrestlingManagerSchema(BaseModel):

    match_days: List[int]
    cards: List[WrestlingTradingCardSchema]
    collections: List[CardCollectionSchema]
    log_channel_id: Optional[int]
    wrestling_limited_manager: WrestlingLimitedManagerSchema
    booster_slots: List[WrestlingBoosterSlotConfigSchema]
    jackpot_card_index: Optional[int] = None
    jackpot_expires_at: Optional[datetime] = None

    class Config:
        from_attributes = True

################################################################################
