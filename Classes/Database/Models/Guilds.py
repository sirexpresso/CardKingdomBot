from sqlalchemy import Column, Integer, BigInteger, ForeignKey
from sqlalchemy.orm import relationship

from .Base import Base
################################################################################

__all__ = ("GuildIDModel","BreakdownRarityModel")

################################################################################
class GuildIDModel(Base):

    __tablename__ = "guild_ids"

    guild_id = Column(BigInteger, primary_key=True)

    # Relationships
    card_manager = relationship("TCGManagerModel", back_populates="guild", uselist=False)
    wrestling_tcg_manager = relationship("WrestlingTCGManagerModel", back_populates="guild", uselist=False)
    breakdown_rarities = relationship("BreakdownRarityModel", back_populates="guild")

################################################################################
class BreakdownRarityModel(Base):
    __tablename__ = "breakdown_rarities"
    id = Column(Integer, primary_key=True)
    guild_id = Column(BigInteger, ForeignKey("guild_ids.guild_id", name="guild_ids_breakdownraritiesfkey"), nullable=False)
    rarity = Column(Integer, nullable=False)
    quantity = Column(Integer, nullable=False)

    # Relationships
    guild = relationship("GuildIDModel", back_populates="breakdown_rarities")