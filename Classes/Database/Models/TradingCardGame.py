from sqlalchemy import (
    Column,
    Integer,
    String,
    ARRAY,
    Boolean,
    TIMESTAMP,
    func,
    ForeignKey,
    BigInteger
)
from sqlalchemy.orm import relationship

from .Base import Base
################################################################################

__all__ = (
    "TCGManagerModel",
    "TradingCardModel",
    "CardCollectionModel",
    "CardCountModel",
    "PrizeCardModel",
    "BoosterSlotConfigModel",
    "RarityWeightModel",
    "CardPasswordModel",
)

################################################################################
class CardPasswordModel(Base):

    __tablename__ = "card_passwords"

    id = Column(Integer, primary_key=True)
    guild_id = Column(BigInteger, ForeignKey("tcg_managers.guild_id", name="card_passwords_tcg_managers_fkey", ondelete="CASCADE"), nullable=False)
    indexes = Column(ARRAY(Integer), nullable=False, server_default="{}")
    password = Column(String, nullable=False)

    # Relationships
    manager = relationship("TCGManagerModel", back_populates="passwords", passive_deletes=True)

################################################################################
class BoosterSlotConfigModel(Base):

    __tablename__ = "booster_slot_configs"

    id = Column(Integer, primary_key=True)
    guild_id = Column(BigInteger, ForeignKey("tcg_managers.guild_id", name="booster_slot_configs_tcg_managers_fkey", ondelete="CASCADE"), nullable=False)
    order = Column(Integer, nullable=False, server_default="0")

    # Relationships
    manager = relationship("TCGManagerModel", back_populates="booster_slots", passive_deletes=True)
    rarity_weights = relationship("RarityWeightModel", back_populates="slot", passive_deletes=True)

################################################################################
class RarityWeightModel(Base):

    __tablename__ = "rarity_weights"

    id  = Column(Integer, primary_key=True)
    slot_id = Column(BigInteger, ForeignKey("booster_slot_configs.id", name="booster_slot_config_rarity_weights_fkey", ondelete="CASCADE"), nullable=False)
    weight = Column(Integer, nullable=False, server_default="1")
    rarity = Column(Integer, nullable=False)

    # Relationships
    slot = relationship("BoosterSlotConfigModel", back_populates="rarity_weights", passive_deletes=True)

################################################################################
class PrizeCardModel(Base):

    __tablename__ = "prize_cards"

    id = Column(Integer, primary_key=True)
    guild_id = Column(BigInteger, ForeignKey("tcg_managers.guild_id", name="prize_cards_tcg_managers_fkey", ondelete="CASCADE"), nullable=False)
    season = Column(Integer, nullable=False, server_default="0")
    indexes = Column(ARRAY(Integer), nullable=False, server_default="{}")

    # Relationships
    manager = relationship("TCGManagerModel", back_populates="prize_cards", passive_deletes=True)

################################################################################
class CardCountModel(Base):

    __tablename__ = "card_counts"

    id = Column(Integer, primary_key=True)
    collection_id = Column(Integer, ForeignKey("card_collections.id", name="card_counts_card_collections_fkey", ondelete="CASCADE"), nullable=False)
    card_id = Column(Integer, ForeignKey("trading_cards.id", name="card_counts_trading_cards_fkey", ondelete="CASCADE"), nullable=False)
    quantity = Column(Integer, nullable=False, server_default="0")

    # Relationships
    collection = relationship("CardCollectionModel", back_populates="cards", passive_deletes=True)

################################################################################
class CardCollectionModel(Base):

    __tablename__ = "card_collections"

    id = Column(Integer, primary_key=True)
    guild_id = Column(BigInteger, ForeignKey("tcg_managers.guild_id", name="card_collections_tcg_managers_fkey", ondelete="CASCADE"), nullable=False)
    user_id = Column(BigInteger, nullable=False)
    pulls = Column(Integer, nullable=False, server_default="3")
    cooldown = Column(TIMESTAMP(False), nullable=True)
    currency = Column(Integer, nullable=False, server_default="0")
    jackpot_claimed_expires_at = Column(TIMESTAMP(False), nullable=True)

    # Relationships
    manager = relationship("TCGManagerModel", back_populates="collections", passive_deletes=True)
    cards = relationship("CardCountModel", back_populates="collection", passive_deletes=True)

################################################################################
class TradingCardModel(Base):

    __tablename__ = "trading_cards"

    id = Column(Integer, primary_key=True)
    guild_id = Column(BigInteger, ForeignKey("tcg_managers.guild_id", name="trading_cards_tcg_managers_fkey", ondelete="CASCADE"), nullable=False)
    index = Column(Integer, nullable=False)
    name = Column(String, nullable=True)
    description = Column(String, nullable=True)
    image = Column(String, nullable=True)
    rarity = Column(Integer, nullable=False, server_default="0")
    season = Column(Integer, nullable=False, server_default="0")
    team = Column(Integer, nullable=False, server_default="0")

    # Relationships
    manager = relationship("TCGManagerModel", back_populates="cards", passive_deletes=True)

################################################################################
class TCGManagerModel(Base):

    __tablename__ = "tcg_managers"

    guild_id = Column(BigInteger, ForeignKey("guild_ids.guild_id", name="tcg_managers_guild_ids_fkey", ondelete="CASCADE"), primary_key=True)
    match_days = Column(ARRAY(Integer), nullable=False, server_default="{}")
    log_channel_id = Column(BigInteger, nullable=True)
    jackpot_card_index = Column(Integer, nullable=True)
    jackpot_expires_at = Column(TIMESTAMP(False), nullable=True)

    # Relationships
    guild = relationship("GuildIDModel", back_populates="card_manager", passive_deletes=True)
    cards = relationship("TradingCardModel", back_populates="manager", passive_deletes=True)
    collections = relationship("CardCollectionModel", back_populates="manager", passive_deletes=True)
    prize_cards = relationship("PrizeCardModel", back_populates="manager", passive_deletes=True)
    booster_slots = relationship("BoosterSlotConfigModel", back_populates="manager", passive_deletes=True)
    passwords = relationship("CardPasswordModel", back_populates="manager", passive_deletes=True)

################################################################################
