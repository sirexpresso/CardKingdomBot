from __future__ import annotations

from typing import TYPE_CHECKING, List, Any, Dict, Optional

from discord import Embed, EmbedField, Interaction

from UI.Common import FroggeSelectView, FroggeMultiMenuSelect
from UI.TradingCardGame import LimitedCardsMenuView, AddPasswordModal
from .WrestlingPrizeCard import WrestlingPrizeCard
from Utilities import Utilities as U
from Classes.Enums import Season
from .WrestlingCardPassword import WrestlingCardPassword
from ..Errors import MaxItemsReached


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
        "_passwords",
    )

    MAX_PASSWORDS = 80

################################################################################
    def __init__(self, mgr: WrestlingManager, **kwargs) -> None:

        self._mgr: WrestlingManager = mgr

        # self._giveaway_mgr: GiveawayManager = GiveawayManager(self)
        self._prizes: List[WrestlingPrizeCard] = kwargs.get("prizes", [])
        self._passwords: List[WrestlingCardPassword] = kwargs.get("passwords", [])

################################################################################
    def load_all(self, data: Dict[str, Any]) -> None:

        self._prizes = [WrestlingPrizeCard.load(self, d) for d in data["wrestling_prize_cards"]]
        self._passwords = [WrestlingCardPassword.load(self, d) for d in data["passwords"]]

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
                "There is no current giveaway running.\n\n"
                
                f"[`{len(self._passwords)}`] Passwords Registered"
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
    def _get_password(self, pw_id: int) -> Optional[WrestlingCardPassword]:

        return next((p for p in self._passwords if p.id == int(pw_id)), None)

################################################################################
    async def add_password(self, interaction) -> None:

        if len(self._passwords) >= self.MAX_PASSWORDS:
            error = MaxItemsReached("Card Passwords", self.MAX_PASSWORDS)
            await interaction.respond(embed=error, ephemeral=True)
            return

        modal = AddPasswordModal()

        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        indexes, password = modal.value

        remaining = indexes.copy()
        for i in indexes:
            if self._mgr.card_manager.get_card_by_index(i):
                remaining.remove(i)

        if remaining:
            await interaction.respond(
                f"The following indexes do not exist: {', '.join(str(i) for i in remaining)}"
            )
            return

        new_password = WrestlingCardPassword.new(self, indexes, password)
        self._passwords.append(new_password)

        await interaction.respond("Password Added")

################################################################################
    async def view_passwords(self, interaction: Interaction) -> None:

        if not self._passwords:
            await interaction.respond(
                embed=U.make_embed(
                    title="Password Cards",
                    description="*No passwords are currently registered.*"
                ),
                ephemeral=True
            )
            return

        lines = []
        for pw in self._passwords:
            cards = [self._mgr.card_manager.get_card_by_index(i) for i in pw.indexes]
            card_str = ", ".join(
                f"`{i}` {c.propername}" if c else f"`{i}` *(unknown)*"
                for i, c in zip(pw.indexes, cards)
            )
            lines.append(f"**`{pw.password}`** → {card_str}")

        await interaction.respond(
            embed=U.make_embed(
                title=f"Password Cards [{len(self._passwords)}]",
                description="\n".join(lines)
            ),
            ephemeral=True
        )

################################################################################
    async def remove_password(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="__Remove Password__",
            description="Select the password you want to remove."
        )
        options = [w.select_option() for w in self._passwords]
        view = FroggeMultiMenuSelect(interaction.user, options)

        await interaction.respond(embed=prompt, view=view)
        await view.wait()

        if not view.complete or view.value is False:
            return

        password = self._get_password(view.value)
        await password.remove(interaction)

        await interaction.respond("Password Removed")

################################################################################
    async def enter_password(self, interaction: Interaction, pw: str) -> bool:

        password = next((p for p in self._passwords if p.password.lower() == pw.lower()), None)
        if password is None:
            return False

        cards = [self._mgr.card_manager.get_card_by_index(i) for i in password.indexes]
        for c in cards:
            if c is None:
                error = U.make_error(
                    title="Invalid Password",
                    message="One or more cards have been removed from the system.",
                    solution="Please contact an admin for assistance. ♥"
                )
                await interaction.respond(embed=error, ephemeral=True)
                return True

        collection = self._mgr.collection_manager[interaction.user.id]
        remaining = cards.copy()

        for card in cards:
            if card in collection:
                remaining.remove(card)

        if not remaining:
            error = U.make_error(
                title="Invalid Password",
                message="You have already received all of the cards from this password.",
                solution="Please try another password. ♥"
            )
            await interaction.respond(embed=error, ephemeral=True)
            return True

        for card in remaining:
            collection.add_card(card)

        if len(cards) > 1:
            card_img = await self._mgr.generate_cards_image(cards)
        else:
            card_img = cards[0].image

        card_str = "\n".join([f"- {card.index}. {card.propername}" for card in cards])
        confirm = U.make_embed(
            title="Password Accepted",
            description=(
                f"Congratulations! You have received the following card(s):\n\n"

                f"**{card_str}**\n\n"
            ),
            image_url = card_img,
            footer_icon = interaction.user.avatar.url,
            footer_text = interaction.user.display_name
        )
        await interaction.respond(embed=confirm, ephemeral=True)
        return True

################################################################################