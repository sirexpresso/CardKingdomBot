from sqlalchemy import Column, Integer, BigInteger, ForeignKey
from sqlalchemy.orm import relationship

from .Base import Base
################################################################################

__all__ = ("GuildIDModel",)

################################################################################
class GuildIDModel(Base):

    __tablename__ = "guild_ids"

    guild_id = Column(BigInteger, primary_key=True)

    # Relationships
    card_manager = relationship("TCGManagerModel", back_populates="guild", uselist=False)
    wrestling_tcg_manager = relationship("WrestlingTCGManagerModel", back_populates="guild", uselist=False)

################################################################################
