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
    "WrestlingTCGManagerModel",
    "WrestlingTradingCardModel",
    "WrestlingCardCollectionModel",
    "WrestlingCardCountModel",
    "WrestlingPrizeCardModel",
    "WrestlingBoosterSlotConfigModel",
    "WrestlingRarityWeightModel",
    "WrestlingPasswordModel",
)

################################################################################
class WrestlingPasswordModel(Base):

    __tablename__ = "wrestling_passwords"

    id = Column(Integer, primary_key=True)
    guild_id = Column(BigInteger, ForeignKey("wrestling_managers.guild_id", name="passwords_wrestling_managers_fkey", ondelete="CASCADE"), nullable=False)
    password = Column(String, nullable=False)
    indexes = Column(ARRAY(Integer), nullable=False, server_default="{}")

    # Relationships
    manager = relationship("WrestlingTCGManagerModel", back_populates="passwords", passive_deletes=True)

################################################################################
class WrestlingBoosterSlotConfigModel(Base):

    __tablename__ = "wrestling_booster_slot_configs"

    id = Column(Integer, primary_key=True)
    guild_id = Column(BigInteger, ForeignKey("wrestling_managers.guild_id", name="booster_slot_configs_wrestling_managers_fkey", ondelete="CASCADE"), nullable=False)
    order = Column(Integer, nullable=False, server_default="0")

    # Relationships
    manager = relationship("WrestlingTCGManagerModel", back_populates="booster_slots", passive_deletes=True)
    rarity_weights = relationship("WrestlingRarityWeightModel", back_populates="slot", passive_deletes=True)

################################################################################
class WrestlingRarityWeightModel(Base):

    __tablename__ = "wrestling_rarity_weights"

    id = Column(Integer, primary_key=True)
    slot_id = Column(BigInteger, ForeignKey("wrestling_booster_slot_configs.id", name="booster_slot_config_rarity_weights_fkey", ondelete="CASCADE"), nullable=False)
    weight = Column(Integer, nullable=False, server_default="1")
    rarity = Column(Integer, nullable=False)

    # Relationships
    slot = relationship("WrestlingBoosterSlotConfigModel", back_populates="rarity_weights", passive_deletes=True)
################################################################################
class WrestlingPrizeCardModel(Base):

    __tablename__ = "wrestling_prize_cards"

    id = Column(Integer, primary_key=True)
    guild_id = Column(BigInteger, ForeignKey("wrestling_managers.guild_id", name="prize_cards_wrestling_managers_fkey", ondelete="CASCADE"), nullable=False)
    season = Column(Integer, nullable=False, server_default="0")
    indexes = Column(ARRAY(Integer), nullable=False, server_default="{}")

    # Relationships
    manager = relationship("WrestlingTCGManagerModel", back_populates="wrestling_prize_cards", passive_deletes=True)

################################################################################
class WrestlingCardCountModel(Base):

    __tablename__ = "wrestling_card_counts"

    id = Column(Integer, primary_key=True)
    collection_id = Column(Integer, ForeignKey("wrestling_card_collections.id", name="wrestling_card_counts_wrestling_card_collections_fkey", ondelete="CASCADE"), nullable=False)
    card_id = Column(Integer, ForeignKey("wrestling_trading_cards.id", name="wrestling_card_counts_wrestling_trading_cards_fkey", ondelete="CASCADE"), nullable=False)
    quantity = Column(Integer, nullable=False, server_default="0")

    # Relationships
    collection = relationship("WrestlingCardCollectionModel", back_populates="cards", passive_deletes=True)

################################################################################
class WrestlingCardCollectionModel(Base):

    __tablename__ = "wrestling_card_collections"

    id = Column(Integer, primary_key=True)
    guild_id = Column(BigInteger, ForeignKey("wrestling_managers.guild_id", name="wrestling_card_collections_wrestling_managers_fkey", ondelete="CASCADE"), nullable=False)
    user_id = Column(BigInteger, nullable=False)
    pulls = Column(Integer, nullable=False, server_default="3")
    cooldown = Column(TIMESTAMP(False), nullable=True)
    currency = Column(Integer, nullable=False, server_default="0")
    jackpot_claimed_expires_at = Column(TIMESTAMP(False), nullable=True)

    # Relationships
    manager = relationship("WrestlingTCGManagerModel", back_populates="collections", passive_deletes=True)
    cards = relationship("WrestlingCardCountModel", back_populates="collection", passive_deletes=True)

################################################################################
class WrestlingTradingCardModel(Base):

    __tablename__ = "wrestling_trading_cards"

    id = Column(Integer, primary_key=True)
    guild_id = Column(BigInteger, ForeignKey("wrestling_managers.guild_id", name="wrestling_trading_cards_wrestling_managers_fkey", ondelete="CASCADE"), nullable=False)
    index = Column(Integer, nullable=False)
    name = Column(String, nullable=True)
    description = Column(String, nullable=True)
    image = Column(String, nullable=True)
    rarity = Column(Integer, nullable=False, server_default="0")
    season = Column(Integer, nullable=False, server_default="0")
    faction = Column(Integer, nullable=False, server_default="0")

    # Relationships
    manager = relationship("WrestlingTCGManagerModel", back_populates="cards", passive_deletes=True)

################################################################################
class WrestlingTCGManagerModel(Base):

    __tablename__ = "wrestling_managers"

    guild_id = Column(BigInteger, ForeignKey("guild_ids.guild_id", name="tcg_managers_guild_ids_fkey", ondelete="CASCADE"), primary_key=True)
    match_days = Column(ARRAY(Integer), nullable=False, server_default="{}")
    log_channel_id = Column(BigInteger, nullable=True)
    jackpot_card_index = Column(Integer, nullable=True)
    jackpot_expires_at = Column(TIMESTAMP(False), nullable=True)

    # Relationships
    guild = relationship("GuildIDModel", back_populates="wrestling_tcg_manager", passive_deletes=True)
    cards = relationship("WrestlingTradingCardModel", back_populates="manager", passive_deletes=True)
    collections = relationship("WrestlingCardCollectionModel", back_populates="manager", passive_deletes=True)
    wrestling_prize_cards = relationship("WrestlingPrizeCardModel", back_populates="manager", passive_deletes=True)
    booster_slots = relationship("WrestlingBoosterSlotConfigModel", back_populates="manager", passive_deletes=True)
    passwords = relationship("WrestlingPasswordModel", back_populates="manager", passive_deletes=True)

################################################################################
