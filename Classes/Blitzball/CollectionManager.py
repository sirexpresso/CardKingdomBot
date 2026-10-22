from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, List, Dict, Any

from discord import Interaction, User

from Assets import BotImages
from UI.Common import BasicTextModal, BasicNumberModal
from Utilities import Utilities as U, chicago_now
from Classes.Enums import Season
from .CardCollection import CardCollection
from .Trade import Trade
from .BoosterConfiguration import BoosterConfiguration

if TYPE_CHECKING:
    from Classes import BlitzballManager, CWTBot, CardManager, GuildData
################################################################################

__all__ = ("CollectionManager", )

################################################################################
class CollectionManager:

    __slots__ = (
        "_mgr",
        "_collections",
        "_trades",
        "_booster_config",
    )

################################################################################
    def __init__(self, mgr: BlitzballManager) -> None:

        self._mgr: BlitzballManager = mgr

        self._collections: List[CardCollection] = []
        self._trades: List[Trade] = []
        self._booster_config: BoosterConfiguration = BoosterConfiguration(self)

################################################################################
    def load_all(self, data: List[Dict[str, Any]], slotdata: List[Dict[str, Any]]) -> None:

        self._collections = [CardCollection.load(self, d) for d in data]
        self._trades = []
        self._booster_config.load(slotdata)

################################################################################
    def __getitem__(self, user_id: int) -> CardCollection:

        ret = next((c for c in self._collections if c._user.id == int(user_id)), None)

        if ret is None:
            ret = CardCollection.new(self, user_id)
            self._collections.append(ret)

        return ret

################################################################################
    @property
    def bot(self) -> CWTBot:

        return self._mgr.bot

################################################################################
    @property
    def guild(self) -> GuildData:

        return self._mgr.guild

################################################################################
    @property
    def guild_id(self) -> int:

        return self._mgr.guild_id

################################################################################
    @property
    def card_manager(self) -> CardManager:

        return self._mgr.card_manager

################################################################################
    @property
    def all_collections(self) -> List[CardCollection]:

        return self._collections

################################################################################
    @property
    def jackpot(self):

        return self._mgr.jackpot

################################################################################
    @property
    def current_trades(self) -> List[Trade]:

        return self._trades

################################################################################
    async def open_booster(self, interaction: Interaction, season: Season) -> None:

        await interaction.response.defer(ephemeral=True, invisible=False)

        coll = self[interaction.user.id]
        if not coll.is_eligible_for_pull():
            await interaction.respond("You have no more pulls left for this period.", ephemeral=True)
            return

        qty = 4
        match season:
            case Season.Season_One:
                cards = self.card_manager.season1_cards
            case Season.Season_Two:
                cards = self.card_manager.season2_cards
            case Season.Season_Three:
                cards = self.card_manager.season3_cards
            case Season.Season_Four:
                cards = self.card_manager.season4_cards
            case _:
                cards = self.card_manager.all_cards
                qty = 6

        selection = [
            cfg.getrandomcard(cards)
            for cfg in self._booster_config.card_configs[:qty]
        ]
        selection.sort(key=lambda c: c.index)
        card_str = "\n".join(f"- {c.index:03d}. {c.propername} ({c.rarity.proper_name})" for c in selection)

        coll.handle_pull()
        for card in selection:
            coll.add_card(card)

        # Jackpot check — first pull of the featured card this week wins 500 ⚡
        jackpot = self.jackpot
        jackpot_card_won = None
        if jackpot and jackpot.is_active and coll.jackpot_claimed_expires_at != jackpot.expires_at:
            jackpot_card_won = next((c for c in selection if c.index == jackpot.card_index), None)
            if jackpot_card_won is not None:
                coll.jackpot_claimed_expires_at = jackpot.expires_at
                coll.currency += jackpot.bonus

        confirm = U.make_embed(
            title="Booster Pack",
            description=(
                "You have opened a booster pack!\n\n"
                "Here are the cards you have received:\n"
                f"{card_str}"
            ),
            image_url=await self._mgr.generate_cards_image(selection)
        )
        await interaction.respond(embed=confirm, ephemeral=True)

        if jackpot_card_won is not None:
            jackpot_embed = U.make_embed(
                title="🎰 Blackjaque's Jackpot!",
                description=(
                    f"Lookie here, lucky you! You just got my jackpot-filly-do!"
                    f"You pulled **{jackpot_card_won.propername}** and earned "
                    f"**{jackpot.bonus} ⚡ bonus Card Shards!**\n\n"
                    f"⚡ **New Balance:** `{coll.currency}`"
                ),
                image_url=BotImages.BJjackpot,
            )
            await interaction.respond(embed=jackpot_embed, ephemeral=True)

################################################################################
    async def user_menu(self, interaction: Interaction, user: User) -> None:

        collection = self[user.id]
        await collection.menu(interaction)

################################################################################
    def create_trade(self, user: User, target: User, offer: List[int]) -> None:

        self._trades.append(Trade(self, user.id, target.id, offer))

################################################################################
    async def display_card(self, interaction: Interaction) -> None:

        user_data = self[interaction.user.id]
        await user_data.display_card(interaction)

################################################################################
    async def bulk_add_cards(self, interaction: Interaction) -> None:

        modal = BasicTextModal(
            title=f"Bulk Add Cards",
            attribute=f"ID Number(s)",
            example="1,2,3,4,5",
        )

        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        indexes = [int(i) for i in modal.value.split(",")]
        inter = await interaction.respond(f"**Processing Bulk Add...**")

        for col in self._collections:
            for idx in indexes:
                col.add_card_by_index(idx)

        await inter.delete()

        confirm = U.make_embed(
            title=f"Bulk add Successful",
            description=f"Added `{len(indexes)}` cards to `{len(self._collections)}` collections."
        )
        await interaction.respond(embed=confirm, ephemeral=True)

################################################################################
    async def add_cards_to_user(self, interaction: Interaction) -> None:

        modal = BasicTextModal(
            title=f"Add Cards to User",
            attribute="ID Number(s)",
            example="1,2,3,4,5",
        )

        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        indexes = [int(i) for i in modal.value.split(",")]
        cards = []
        for idx in indexes:
            card = self.card_manager.get_card_by_index(idx)
            if card is not None:
                cards.append(card)
            else:
                await interaction.respond(f"Card `{idx}` not found.")
                return

        prompt = U.make_embed(
            title=f"Shuffling the Deck",
            description=f"Who is this going to? (@requested user)"
        )
        user = await U.listen_for(interaction, prompt, U.MentionableType.User)
        if user is None:
            return

        user_data = self[user.id]
        card_str = str()

        for card in cards:
            user_data.add_card(card)
            card_str += f"{card.index}. {card.name}\n"

        await interaction.respond(
            f"Well well well, {user.mention}, You have been given Card(s):\n"
            f"`{card_str}`\n"
            f"A gift from **Card Kingdom** to you!"
        )

################################################################################
    async def remove_cards_from_user(self, interaction: Interaction) -> None:

        modal = BasicTextModal(
            title=f"Remove cards from User.",
            attribute="ID Numbers",
            example="1,2,3,4,5",
        )
        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        indexes = [int(i) for i in modal.value.split(",")]
        cards = []
        for idx in indexes:
            card = self.card_manager.get_card_by_index(idx)
            if card is not None:
                cards.append(card)
            else:
                await interaction.respond(f"Card `{idx}` not found.")
                return
        prompt = U.make_embed(
            title=f"shuffling the Deck",
            description=f"Who are we taking from? (@requested user)"
        )
        user = await U.listen_for(interaction, prompt, U.MentionableType.User)
        if user is None:
            return
        user_data = self[user.id]
        card_str = str()

        for card in cards:
            user_data.remove_card_by_index(card.index)
            card_str += f"{card.index}. {card.name}\n"

        await interaction.respond(
            f"Removing the following card(s) from {user.mention}:\n"
            f"`{card_str}`\n",
            ephemeral=True
        )

################################################################################
    async def give_shards_to_user(self, interaction: Interaction) -> None:

        modal = BasicNumberModal(
            title="Give Card Shards to User",
            attribute="Shard Amount",
            example="eg. '100'",
            max_length=6,
        )
        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        amount = modal.value
        if amount <= 0:
            await interaction.respond("Amount must be greater than 0.", ephemeral=True)
            return

        prompt = U.make_embed(
            title="Give Card Shards",
            description=f"Who should receive **{amount} ⚡ Card Shards**? (@mention user)"
        )
        user = await U.listen_for(interaction, prompt, U.MentionableType.User)
        if user is None:
            return

        collection = self[user.id]
        collection.currency += amount

        await interaction.respond(
            embed=U.make_embed(
                title="Card Shards Given!",
                description=(
                    f"**{amount} ⚡ Card Shards** have been added to {user.mention}'s EBL collection.\n"
                    f"⚡ **New Balance:** `{collection.currency}`"
                )
            ),
            ephemeral=True
        )

################################################################################
    async def rarity_menu(self, interaction: Interaction) -> None:

        await self._booster_config.menu(interaction)

################################################################################
    def check_cooldowns(self) -> None:

        for coll in self._collections:
            if coll.cooldown_dt is not None and coll.cooldown_dt <= chicago_now():
                coll.reset_cooldown()

################################################################################
    def display(self) -> Dict[str, Any]:

        return {
            "collections": [c.display() for c in self._collections],
            "trades": [t.display() for t in self._trades],
            "booster_config": self._booster_config.display()
        }

