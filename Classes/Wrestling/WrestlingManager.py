from __future__ import annotations

from datetime import datetime
import os
from io import BytesIO

from Assets import BotImages

from typing import TYPE_CHECKING, List, TypeVar, Any, Dict, Optional

import requests
from PIL import Image, UnidentifiedImageError
from discord import Embed, Interaction, File, User, TextChannel, SelectOption

from Classes.Core.LazyLoadable import LazyChannel
from Classes.Core.JackpotCard import JackpotCard
from UI.Common import FroggeSelectView, ConfirmCancelView, BasicNumberModal
from UI.TradingCardGame import BoosterPackOpenView, CooldownMenuView, TCGManagerMenuView
from Utilities import Utilities as U, chicago_now
from .WrestlingCardManager import WrestlingCardManager
from .WrestlingCollectionManager import WrestlingCollectionManager
from .WrestlingLimitedManager import WrestlingLimitedManager
from ..Enums import Weekday, CardRarity, Season

if TYPE_CHECKING:
    from Classes import CWTBot, GuildData
    from Classes.Wrestling import WrestlingTradingCard
################################################################################

__all__ = ("WrestlingManager",)

BM = TypeVar("BM", bound="WrestlingManager")

################################################################################
class WrestlingManager:

    __slots__ = (
        "_state",
        "_match_days",
        "_cards_mgr",
        "_collections",
        "_log_channel",
        "_wrestling_limited_mgr",
        "_jackpot",
    )

################################################################################
    def __init__(self, state: GuildData) -> None:
        self._state: GuildData = state
        self._match_days: List[Weekday] = []

        self._cards_mgr: WrestlingCardManager = WrestlingCardManager(self)
        self._collections: WrestlingCollectionManager = WrestlingCollectionManager(self)
        self._log_channel: LazyChannel = LazyChannel(self, None)
        self._wrestling_limited_mgr: WrestlingLimitedManager = WrestlingLimitedManager(self)
        self._jackpot: Optional[JackpotCard] = None

################################################################################
    def load_all(self, data: Dict[str, Any]) -> None:

        self._match_days = [Weekday(d) for d in data["match_days"]]

        self._cards_mgr.load_all(data["cards"])
        self._collections.load_all(data["collections"], data["booster_slots"])
        self._log_channel = LazyChannel(self, data["log_channel_id"])
        self._wrestling_limited_mgr.load_all(data["wrestling_limited_manager"])

        card_index = data.get("jackpot_card_index")
        expires_at = data.get("jackpot_expires_at")
        if card_index is not None and expires_at is not None:
            self._jackpot = JackpotCard(card_index, expires_at)
            if not self._jackpot.is_active:
                self._jackpot = None

################################################################################
    @property
    def bot(self) -> CWTBot:
        return self._state.bot

################################################################################
    @property
    def guild(self) -> GuildData:
        return self._state

################################################################################
    @property
    def guild_id(self) -> int:
        return self._state.guild_id

################################################################################
    @property
    async def log_channel(self) -> TextChannel:
        return await self._log_channel.get()

    @log_channel.setter
    def log_channel(self, value: Optional[TextChannel]) -> None:
        self._log_channel.set(value)

################################################################################
    @property
    def card_manager(self) -> WrestlingCardManager:
        return self._cards_mgr

################################################################################
    @property
    def collection_manager(self) -> WrestlingCollectionManager:
        return self._collections

################################################################################
    @property
    def match_days(self) -> List[Weekday]:
        self._match_days.sort(key=lambda d: d.value)
        return self._match_days

    @match_days.setter
    def match_days(self, value: List[Weekday]) -> None:
        self._match_days = value
        self.update()

################################################################################
    def update(self) -> None:

        self.bot.db.update.wrestling_tcg_manager(self)

################################################################################
    @property
    def jackpot(self) -> Optional[JackpotCard]:

        return self._jackpot

################################################################################
    def to_dict(self) -> Dict[str, Any]:

        jackpot_dict = self._jackpot.to_dict() if self._jackpot and self._jackpot.is_active else {
            "jackpot_card_index": None,
            "jackpot_expires_at": None,
        }
        return {
            "match_days": [d.value for d in self._match_days],
            "log_channel_id": self._log_channel.id,
            **jackpot_dict,
        }

################################################################################
    async def status(self) -> Embed:

        description = (
            "__**Match Days**__\n"
        )
        description += (
            "\n".join(f"• {d.proper_name}" for d in self.match_days)
        ) if self.match_days else "`No Match Days Set`"
        description += (
            "\n__**Log Channel**__\n"
        )

        log_channel = await self.log_channel
        description += (
            log_channel.mention if log_channel is not None else "`Not Set`"
        )

        return U.make_embed(
            title="Wrestling Manager",
            description=description,
        )

################################################################################
    async def auto_set_jackpot(self) -> None:

        import random
        from datetime import timedelta

        cards = self._cards_mgr.all_cards
        if not cards:
            return

        card = random.choice(cards)
        self._jackpot = JackpotCard(
            card_index=card.index,
            expires_at=chicago_now() + timedelta(days=7),
        )
        self.update()

        log_channel = await self.log_channel
        if log_channel is not None:
            await log_channel.send(
                embed=U.make_embed(
                    title="🎰 Weekly Jackpot Auto-Selected!",
                    description=(
                        f"**{card.propername}** *({card.rarity.proper_name})* is the new CRW Jackpot card!\n\n"
                        f"**Bonus:** `{JackpotCard.BONUS} ⚡ Card Shards`\n"
                        f"**Expires:** {U.format_dt(self._jackpot.expires_at)}"
                    ),
                    color=card.rarity.color,
                )
            )

################################################################################
    async def set_jackpot(self, interaction: Interaction) -> None:

        from datetime import timedelta

        modal = BasicNumberModal(
            title="Set Jackpot Card",
            attribute="Card ID",
            example="eg. '069'",
            max_length=4,
        )
        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        card = self._cards_mgr.get_card_by_index(modal.value)
        if card is None:
            await interaction.respond(
                embed=U.make_error(
                    title="Card Not Found",
                    message=f"No CRW card with ID `{modal.value}` exists.",
                    solution="Check the card ID and try again."
                ),
                ephemeral=True
            )
            return

        self._jackpot = JackpotCard(
            card_index=card.index,
            expires_at=chicago_now() + timedelta(days=7),
        )
        self.update()

        await interaction.respond(
            embed=U.make_embed(
                title="🎰 Jackpot Set!",
                description=(
                    f"**{card.propername}** *({card.rarity.proper_name})* is now the CRW Jackpot card!\n\n"
                    f"**Bonus:** `{JackpotCard.BONUS} ⚡ Card Shards`\n"
                    f"**Expires:** {U.format_dt(self._jackpot.expires_at)}"
                ),
                color=card.rarity.color,
            ),
            ephemeral=True
        )

################################################################################
    async def menu(self, interaction: Interaction) -> None:

        embed = await self.status()
        view = TCGManagerMenuView(interaction.user, self)

        await interaction.respond(embed=embed, view=view, ephemeral=True)
        await view.wait()

################################################################################
    async def set_match_days(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="Set Match Days",
            description=(
                "Please select the days of the week you would like to have matches on."
            )
        )
        view = FroggeSelectView(interaction.user, Weekday.select_options(), multi_select=True)

        await interaction.respond(embed=prompt, view=view )
        await view.wait()

        if not view.complete or view.value is False:
            return

        self.match_days = [Weekday(int(d)) for d in view.value]

################################################################################
    async def booster(self, interaction: Interaction) -> None:

        if chicago_now().weekday() not in [d.value for d in self.match_days]:
            await interaction.respond("Wrestling matches are not scheduled for today.", ephemeral=True)
            return

        prompt = U.make_embed(
            title="__Open Booster Pack__",
            description=(
                "Please select the type of booster pack you would like to open."
            ),
            image_url=BotImages.CRWCrown
        )
        view = BoosterPackOpenView(interaction.user, self)

        await interaction.respond(embed=prompt, view=view, ephemeral=True)

        await view.wait()

################################################################################
    async def open_pack(self, interaction: Interaction, season: Season) -> None:

        await self._collections.open_booster(interaction, season)

################################################################################
    async def rarity_config_menu(self, interaction: Interaction) -> None:
        await self._collections.rarity_menu(interaction)

################################################################################
    async def card_management_menu(self, interaction: Interaction) -> None:

        await self._cards_mgr.menu(interaction)

################################################################################
    async def generate_cards_image(self, cards: List[WrestlingTradingCard]) -> str:

        slot_width = 150
        slot_height = 210

        canvas_width = slot_width * len(cards)
        canvas_height = slot_height
        canvas = Image.new('RGBA', (canvas_width, canvas_height), (255, 255, 255, 0))  # Transparent background

        for i, card in enumerate(cards):
            if not card.image:
                continue

            try:
                # Download the card image from the URL
                response = requests.get(card.image)
                card_image = Image.open(BytesIO(response.content))
            except UnidentifiedImageError:
                continue
            else:
                # Resize the card image to fit within the slot
                card_image = card_image.resize((slot_width, slot_height))

            # Calculate the position to paste the card on the canvas
            position = (i * slot_width, 0)
            try:
                canvas.paste(card_image, position, card_image)
            except ValueError:
                pass

        date_str = chicago_now().isoformat().replace(":", "_")
        filepath = f"CardsImage-{date_str}.png"
        canvas.save(filepath)

        file = File(filepath)
        dump = await self.bot._img_dump.send(file=file)

        try:
            os.remove(filepath)
        except FileNotFoundError:
            pass

        return dump.attachments[0].url

################################################################################
    async def user_collection_menu(self, interaction: Interaction) -> None:

        await self._collections.user_menu(interaction, interaction.user)

################################################################################
    async def user_ctx_menu(self, interaction: Interaction, user: User) -> None:

        await self._collections.user_menu(interaction, user)

################################################################################
    async def display_card(self, interaction: Interaction) -> None:

        await self._collections.display_card(interaction)

################################################################################
    async def bulk_add_cards(self, interaction: Interaction) -> None:

        await self._collections.bulk_add_cards(interaction)

################################################################################
    async def add_cards_to_user(self, interaction: Interaction) -> None:

        await self._collections.add_cards_to_user(interaction)

################################################################################
    async def remove_cards_from_user(self, interaction: Interaction) -> None:

        await self._collections.remove_cards_from_user(interaction)

################################################################################
    async def give_shards_to_user(self, interaction: Interaction) -> None:

        await self._collections.give_shards_to_user(interaction)

################################################################################
    async def limited_cards_menu(self, interaction: Interaction) -> None:
        await self._wrestling_limited_mgr.prize_card_menu(interaction)

################################################################################
    async def set_log_channel(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="Set Log Channel",
            description="Enter the Log channel ID"
        )
        channel = await U.select_channel(interaction, self._state, "log_channel", prompt)
        if channel is None:
            return

        self.log_channel = channel

################################################################################
    async def check_completion(self, interaction: Interaction) -> None:

        Options = [
            SelectOption(
                label="Season 1",
                value="0"
            ),
            SelectOption(
                label="Season 2",
                value="1"
            )
        ]
        prompt = U.make_embed(
            title="which season would you like to check?",
            description="please select the season you would like to check completion for...",
            image_url=BotImages.CRWCrown,
            )
        view = FroggeSelectView(interaction.user, Options)

        await interaction.respond(embed=prompt, view=view)
        await view.wait()

        if not view.complete or view.value is False:
            return
        season = Season(int(view.value))

        if season is Season.Season_One:
            source = self.card_manager.season1_cards
        elif season is Season.Season_Two:
            source = self.card_manager.season2_cards
        else:
            source = self.card_manager.season3_cards

        collection = self._collections[interaction.user.id]

        completion_cards = next((p for p in self._wrestling_limited_mgr.wrestling_prize_cards if p.season == season), None)
        if completion_cards is None:
            await interaction.respond(f"there are no completion cards for season {season.proper_name}!", ephemeral=True)
            return

        cards = [self.card_manager.get_card_by_index(c) for c in completion_cards.indexes]
        for card in cards:
            if card in collection:
                await interaction.respond("You already have the limited cards. Thanks for being great!", ephemeral=True)
                return

        remaining = source.copy()
        for card in source:
            if card.rarity is CardRarity.Limited:
                remaining.remove(card)
            if card in collection:
                remaining.remove(card)

        if len(remaining) != 0:
            await interaction.respond(f"you are missing {len(remaining)} cards from {season.proper_name}!", ephemeral=True)
            return

        for card in cards:
            collection.add_card(card)

        if len(cards) > 1:
            card_img = await self.generate_cards_image(cards)
        else:
            card_img = cards[0].image

        prompt = U.make_embed(
            title="Congratulations!",
            description=f"You have completed the limited cards for {season.proper_name}!",
            image_url=card_img,
            footer_icon=interaction.user.avatar.url,
            footer_text=interaction.user.display_name
        )
        await interaction.respond(embed=prompt, ephemeral=True)

        log_channel = await self.log_channel
        if log_channel is not None:
            await log_channel.send(embed=prompt)

################################################################################
    def check_cooldowns(self) -> None:

        self._collections.check_cooldowns()

################################################################################
    async def global_cooldown(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="Reset Global Cooldown",
            description="Reset everyone's cooldowns"
        )
        view = ConfirmCancelView(interaction.user, return_interaction=True)
        await interaction.respond(embed=prompt, view=view, ephemeral=True)
        await view.wait()

        if not view.complete or view.value is False:
            return

        _, inter = view.value
        await inter.response.defer(invisible=False, ephemeral=True)

        self._global_reset()

        await inter.respond(f"Cooldown reset complete", ephemeral=True)

################################################################################
    def _global_reset(self) -> None:

        for collection in self._collections.all_collections:
            collection.reset_cooldown()

################################################################################
    async def single_cooldown(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="What User's Cooldown do you want to reset",
            description=f"@ the user who's cooldown you want to reset.\n\n"

        )
        user = await U.listen_for(interaction, prompt, U.MentionableType.User)
        if user is None:
            return

        collection = self._collections[user.id]

        collection.reset_cooldown()

        await interaction.respond(f"{user.mention}'s cooldown has been reset", ephemeral=True)


################################################################################

    async def cooldown_menu(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="Cooldown Manager",
            description="Which Cooldown are you resetting? (Global/User)...",
        )
        view = CooldownMenuView(interaction.user, self)
        await interaction.respond(embed=prompt, view=view, ephemeral=True)
        await view.wait()

################################################################################
    async def enter_password(self, interaction: Interaction, pw: str) -> None:

        return await self._wrestling_limited_mgr.enter_password(interaction, pw)

################################################################################