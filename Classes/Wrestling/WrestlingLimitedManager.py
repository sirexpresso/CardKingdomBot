from __future__ import annotations

from typing import TYPE_CHECKING, List, Any, Dict

from discord import Embed, EmbedField, Interaction

from UI.Common import FroggeSelectView
from UI.TradingCardGame import LimitedCardsMenuView
from .WrestlingPrizeCard import WrestlingPrizeCard
from Utilities import Utilities as U
from Classes.Enums import Season

if TYPE_CHECKING:
    from Classes import CWTBot
    from Classes.Wrestling import WrestlingManager
################################################################################

__all__ = ("WrestlingLimitedManager", )

################################################################################
class WrestlingLimitedManager:

    __slots__ = (
        "_mgr",
        "_giveaway_mgr",
        "_prizes",
    )

################################################################################
    def __init__(self, mgr: WrestlingManager, **kwargs) -> None:

        self._mgr: WrestlingManager = mgr

        # self._giveaway_mgr: GiveawayManager = GiveawayManager(self)
        self._prizes: List[WrestlingPrizeCard] = kwargs.get("prizes", [])

################################################################################
    def load_all(self, data: Dict[str, Any]) -> None:

        self._prizes = [WrestlingPrizeCard.load(self, d) for d in data["wrestling_prize_cards"]]

################################################################################
    @property
    def bot(self) -> CWTBot:

        return self._mgr.bot

################################################################################
    @property
    def guild_id(self) -> int:

        return self._mgr.guild_id

################################################################################
    @property
    def wrestling_prize_cards(self) -> List[WrestlingPrizeCard]:

        return self._prizes

################################################################################
    def status(self) -> Embed:

        return U.make_embed(
            title="Limited Manager",
            description=(
                "There is not current giveaway running."
            ),
            fields=[
                EmbedField(
                    name=prize.season.proper_name,
                    value=", ".join([str(p) for p in prize.indexes])
                )
                for prize in self._prizes
            ]
        )

################################################################################
    async def prize_card_menu(self, interaction: Interaction) -> None:

        embed = self.status()
        view = LimitedCardsMenuView(interaction.user, self)

        await interaction.respond(embed=embed, view=view)
        await view.wait()

################################################################################
    def get_season(self, season: Season) -> List[WrestlingPrizeCard]:

        return [p for p in self._prizes if p.season == season]

################################################################################
    async def add_card(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="__Add Prize Card__",
            description="Select the season for the card you want to add."
        )
        view = FroggeSelectView(interaction.user, Season.select_options())

        await interaction.respond(embed=prompt, view=view)
        await view.wait()

        if not view.complete or view.value is False:
            return

        season = Season(int(view.value))
        existing = self.get_season(season)
        if existing:
            await existing[0].menu(interaction)
            return

        prize = WrestlingPrizeCard.new(self, season)
        self._prizes.append(prize)

        await prize.menu(interaction)

################################################################################
    async def remove_card(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="__Remove Prize Card__",
            description="Select the season for the card you want to remove."
        )
        view = FroggeSelectView(interaction.user, Season.select_options())

        await interaction.respond(embed=prompt, view=view)
        await view.wait()

        if not view.complete or view.value is False:
            return

        season = Season(int(view.value))
        existing = self.get_season(season)
        if not existing:
            await interaction.respond(f"There are no cards set for this season")
            return

        for card in existing:
            card.delete()
        await interaction.respond(f"Cards Deleted")

################################################################################
    async def modify_card(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="__Modify Prize Card__",
            description="Select the season for the card you want to modify."
        )
        view = FroggeSelectView(interaction.user, Season.select_options())

        await interaction.respond(embed=prompt, view=view)
        await view.wait()

        if not view.complete or view.value is False:
            return

        season = Season(int(view.value))
        existing = self.get_season(season)
        if not existing:
            await interaction.respond(f"There are no cards set for this season")
            return

        await existing[0].menu(interaction)

################################################################################
