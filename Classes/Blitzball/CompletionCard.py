from __future__ import annotations

from typing import TYPE_CHECKING, Optional, Dict, Any, List, TypeVar, Type
from discord import Embed, EmbedField, Interaction

from Classes.Enums import Season
from UI.Common import BasicTextModal
from UI.TradingCardGame import PrizeCardStatusView
from Utilities import Utilities as U

if TYPE_CHECKING:
    from Classes import LimitedManager, CWTBot
################################################################################

__all__ = ("CompletionCard",)

PC = TypeVar("PC", bound="PrizeCard")

################################################################################
class CompletionCard:

    __slots__ = (
        "_id",
        "_mgr",
        "_season",
        "_indexes",
    )

################################################################################
    def __init__(self, mgr: LimitedManager, _id: int, **kwargs) -> None:

        self._id: int = _id
        self._mgr: LimitedManager = mgr

        self._season: Season = kwargs.get("season")
        self._indexes: List[int] = kwargs.get("indexes", [])

################################################################################
    @classmethod
    def new(cls: Type[PC], mgr: LimitedManager, season: Season) -> PC:

        new_data = mgr.bot.db.insert.prize_card(mgr.guild_id, season.value)
        return cls(mgr, new_data[0], season=season)

################################################################################
    @classmethod
    def load(cls: Type[PC], mgr: LimitedManager, data: Dict[str, Any]) -> PC:

        return cls(
            mgr=mgr,
            _id=data["id"],
            season=Season(data["season"]),
            indexes=data["indexes"],
        )

################################################################################
    def __eq__(self, other: CompletionCard) -> bool:

        return self.id == other.id

################################################################################
    @property
    def bot(self) -> CWTBot:

        return self._mgr.bot

################################################################################
    @property
    def id(self) -> int:

        return self._id

################################################################################
    @property
    def season(self) -> Season:

        return self._season

################################################################################
    @property
    def indexes(self) -> List[int]:

        return self._indexes

    @indexes.setter
    def indexes(self, value: List[int]) -> None:

        self._indexes = value
        self.update()

################################################################################
    def update(self) -> None:

        self.bot.db.update.prize_card(self)

################################################################################
    def delete(self) -> None:

        self.bot.db.delete.prize_card(self.id)
        self._mgr.prize_cards.remove(self)

################################################################################
    def to_dict(self) -> Dict[str, Any]:

        return {
            "season": self.season.value,
            "indexes": self.indexes,
        }

################################################################################
    def status(self) -> Embed:

        return U.make_embed(
            title=f"Prize Cards For: `{self.season.proper_name}`",
            fields=[
                EmbedField(
                    name="Indexes",
                    value=", ".join(str(i) for i in self.indexes) if self.indexes else "`Not Set`",
                    inline=False,
                ),
            ],
        )

################################################################################
    async def menu(self, interaction: Interaction) -> None:

        status = self.status()
        view = PrizeCardStatusView(interaction.user, self)

        await interaction.respond(embed=status, view=view)
        await view.wait()

################################################################################
    async def set_indexes(self, interaction: Interaction) -> None:

        modal = BasicTextModal(
            title="Set Prize Card Indexes",
            attribute="Indexes",
            cur_val=", ".join(str(i) for i in self.indexes) if self.indexes else None,
        )

        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        indexes = [int(i) for i in modal.value.split(",")]

        remaining = indexes.copy()
        for i in indexes:
            if self._mgr._mgr.card_manager.get_card_by_index(i):
                remaining.remove(i)

        if remaining:
            await interaction.respond(
                f"The following indexes do not exist: {', '.join(str(i) for i in remaining)}"
            )
            return

        self.indexes = indexes

################################################################################
