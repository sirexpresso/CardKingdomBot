from __future__ import annotations


from typing import TYPE_CHECKING, List, Any, Dict, Optional

from discord import Embed, EmbedField, Interaction, SelectOption, File

from .TradingCard import TradingCard
from UI.Common import FroggeSelectView, FroggeMultiMenuSelect, BasicTextModal, InstructionsInfo, BasicNumberModal
from UI.TradingCardGame import CardManagerMenuView
from Utilities import Utilities as U
from Classes.Enums import Season, Team

if TYPE_CHECKING:
    from Classes import CWTBot, BlitzballManager
################################################################################

__all__ = ("CardManager", )

################################################################################
class CardManager:

    __slots__ = (
        "_parent",
        "_cards",
    )

################################################################################
    def __init__(self, mgr: BlitzballManager) -> None:

        self._parent: BlitzballManager = mgr
        self._cards: List[TradingCard] = []

################################################################################
    def load_all(self, data: List[Dict[str, Any]]) -> None:

        self._cards = [TradingCard.load(self, c) for c in data]

################################################################################
    def __len__(self) -> int:

        return len(self.all_cards)

################################################################################
    def __getitem__(self, card_id: int) -> Optional[TradingCard]:

        return next((c for c in self.all_cards if c.id == int(card_id)), None)

################################################################################
    @property
    def bot(self) -> CWTBot:

        return self._parent.bot

################################################################################
    @property
    def guild_id(self) -> int:

        return self._parent.guild_id

################################################################################
    @property
    def all_cards(self) -> List[TradingCard]:

        self._cards.sort(key=lambda x: x.index or 0)
        return self._cards

################################################################################
    @property
    def season1_cards(self) -> List[TradingCard]:

        return [c for c in self.all_cards if c.season == Season.Season_One]

################################################################################
    @property
    def season2_cards(self) -> List[TradingCard]:

        return [c for c in self.all_cards if c.season == Season.Season_Two]

################################################################################
    @property
    def season3_cards(self) -> List[TradingCard]:

        return [c for c in self.all_cards if c.season == Season.Season_Three]

################################################################################
    @property
    def season4_cards(self) -> List[TradingCard]:

        return[c for c in self.all_cards if c.season == Season.Season_Four]

################################################################################
    def get_card_by_index(self, index: int) -> Optional[TradingCard]:

        return next((c for c in self.all_cards if c.index == int(index)), None)

################################################################################
    def status(self) -> Embed:

        return U.make_embed(
            title=f"__Blitzball Card Management__",
            description=(
                f"__**Total Cards:**__ {len(self)}\n"
            ),
            fields=[
                EmbedField(
                    name="__Season One__",
                    value=f"`{len(self.season1_cards)}`",
                    inline=True
                ),
                EmbedField(
                    name="__Season Two__",
                    value=f"`{len(self.season2_cards)}`",
                    inline=True
                ),
                EmbedField(
                    name="__Season Three__",
                    value=f"`{len(self.season3_cards)}`",
                    inline=True
                ),
                EmbedField(
                    name="__Season Four__",
                    value=f"`{len(self.season4_cards)}`",
                    inline=True
                ),
            ]
        )

################################################################################
    async def menu(self, interaction: Interaction) -> None:

        embed = self.status()
        view = CardManagerMenuView(interaction.user, self)

        await interaction.respond(embed=embed, view=view )
        await view.wait()

################################################################################
    async def add_card(self, interaction: Interaction) -> None:

        new_card = TradingCard.new(self)
        self._cards.append(new_card)

        await new_card.menu(interaction)

################################################################################
    async def _select_card(self, interaction: Interaction, op: str) -> Optional[TradingCard]:

        prompt = U.make_embed(
            title=f"__Select Season of Card to {op.title()}__",
            description=(
                f"Please select the season of the card you would like to {op.lower()}."
            )
        )
        view = FroggeSelectView(interaction.user, Season.select_options())

        await interaction.respond(embed=prompt, view=view )
        await view.wait()

        if not view.complete or view.value is False:
            return

        season = Season(int(view.value))

        prompt = U.make_embed(
            title="__Select Team__",
            description=(
                "Please select the team of the card you would like to remove."
            )
        )
        view = FroggeSelectView(interaction.user, Team.select_options())

        await interaction.respond(embed=prompt, view=view )
        await view.wait()

        if not view.complete or view.value is False:
            return

        team = Team(int(view.value))

        match season:
            case Season.Season_One:
                cards = self.season1_cards
            case Season.Season_Two:
                cards = self.season2_cards
            case Season.Season_Three:
                cards = self.season3_cards
            case Season.Season_Four:
                cards = self.season4_cards
            case _:
                raise ValueError(f"Invalid Season {season}")

        cards = [c.select_option() for c in cards if c.team == team]
        prompt = U.make_embed(
            title=f"__Select Card to {op.title()}__",
            description=(
                f"Please select the card you would like to {op.lower()}."
            )
        )
        view = FroggeMultiMenuSelect(interaction.user, cards)

        await interaction.respond(embed=prompt, view=view )
        await view.wait()

        if not view.complete or view.value is False:
            return

        return next((c for c in self.all_cards if c.id == int(view.value)))

################################################################################
    async def modify_card(self, interaction: Interaction) -> None:

        card = await self._select_card(interaction, "modify")
        if card is None:
            return

        await card.menu(interaction)

################################################################################
    async def remove_card(self, interaction: Interaction) -> None:

        card = await self._select_card(interaction, "remove")
        if card is None:
            return

        await card.remove(interaction)

################################################################################
    async def bulk_add_cards(self, interaction: Interaction) -> None:

        modal = BasicTextModal(
            title="Bulk Add Cards",
            attribute="Card Data",
            example="eg. 'card1,card2,card3'",
            max_length=1000,
            instructions=InstructionsInfo(
                placeholder="Enter card names separated by commas.",
                value="Enter card names separated by commas.",
            ),
            multiline=True
        )

        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        card_names = [x.strip() for x in modal.value.split(",")]
        name_str = "\n".join(f"- {n}" for n in card_names)

        prompt = U.make_embed(
            title="__Select Season__",
            description=(
                f"You have entered the following `{len(card_names)}` card names:\n"
                f"{name_str}\n\n"
                
                "Please select the season for the cards you are adding."
            )
        )
        view = FroggeSelectView(interaction.user, Season.select_options())

        await interaction.respond(embed=prompt, view=view )
        await view.wait()

        if not view.complete or view.value is False:
            return

        season = Season(int(view.value))

        prompt = U.make_embed(
            title="__Select Team__",
            description=(
                "Please select the team for the cards you are adding."
            )
        )
        view = FroggeSelectView(interaction.user, Team.select_options(), return_interaction=True)

        await interaction.respond(embed=prompt, view=view )
        await view.wait()

        if not view.complete or view.value is False:
            return

        raw_team, inter = view.value
        team = Team(int(raw_team))

        modal = BasicNumberModal(
            title="Enter Starting Index",
            attribute="Starting Index",
            example="eg. '069'",
            max_length=4,
            instructions=InstructionsInfo(
                placeholder="Enter the starting index for the cards.",
                value="Enter the starting index for the cards.",
            )
        )

        await inter.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        start_idx = modal.value
        idx_range = list(range(int(start_idx), int(start_idx) + len(card_names)))

        existing = []
        for i in idx_range:
            if self._does_index_exist(i):
                existing.append(i)

        if existing:
            error = U.make_embed(
                title="__Bulk Add Cards__",
                description=(
                    f"The following indexes already exist in the database:\n"
                    f"{', '.join(str(i) for i in existing)}"
                )
            )
            await interaction.respond(embed=error )
            return

        created = []
        for i, card in enumerate(card_names):
            new_card = TradingCard.new(
                mgr=self,
                season=season.value,
                team=team.value,
                name=card,
                index=idx_range[i]
            )
            self._cards.append(new_card)
            created.append(new_card)

        created_string = "\n".join(f"- {c.index}. {c.name}" for c in created)
        confirm = U.make_embed(
            title="__Bulk Add Cards__",
            description=(
                f"Successfully added `{len(created)}` cards to the database.\n"
                f"{U.draw_line(extra=30)}\n"
                f"{created_string}"
            ),
        )
        await interaction.respond(embed=confirm)

################################################################################
    def _does_index_exist(self, index: int) -> bool:

        return any(c.index == int(index) for c in self.all_cards)

################################################################################
