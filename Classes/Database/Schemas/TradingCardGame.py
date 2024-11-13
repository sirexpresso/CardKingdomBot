from datetime import datetime
from optparse import Option
from typing import Optional, List

from pydantic import BaseModel
################################################################################

__all__ = (
    "TCGManagerSchema",
    "TradingCardSchema",
    "CardCollectionSchema",
    "CardCountSchema",
)

################################################################################
class CardCountSchema(BaseModel):

    id: int
    card_id: int
    quantity: int

    class Config:
        from_attributes = True

################################################################################
class CardCollectionSchema(BaseModel):

    id: int
    user_id: int
    pulls: int
    cooldown: Optional[datetime]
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
class TCGManagerSchema(BaseModel):

    match_days: List[int]
    cards: List[TradingCardSchema]
    collections: List[CardCollectionSchema]
    log_channel_id: Optional[int]


    class Config:
        from_attributes = True

################################################################################
