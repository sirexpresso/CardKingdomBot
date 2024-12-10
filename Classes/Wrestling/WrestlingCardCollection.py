from __future__ import annotations

from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Dict, List, Type, TypeVar, Optional, Any

from discord import User, Embed, EmbedField, Interaction, NotFound, Forbidden
from discord.ext.pages import Page

from Assets import BotImages
from Classes.Core.LazyLoadable import LazyUser
from Classes.Enums import CardRarity, Season
from UI.Common import Frogginator, BasicTextModal, InstructionsInfo, FroggeSelectView, BasicNumberModal
from UI.TradingCardGame import CardCollectionMenuView
from Utilities import Utilities as U
from .WrestlingCardCount import WrestlingCardCount

if TYPE_CHECKING:
    from Classes.Wrestling import WrestlingCollectionManager, WrestlingTradingCard, Trade
    from Classes import CWTBot, GuildData
################################################################################

__all__ = ("WrestlingCardCollection", )

CC = TypeVar("CC", bound="WrestlingCardCollection")

################################################################################
class WrestlingCardCollection:

    __slots__ = (
        "_id",
        "_mgr",
        "_user",
        "_cards",
        "_pulls",
        "_cooldown",
    )

    PULLS_PER_PERIOD = 3
    COOLDOWN_SECONDS = 60 * 60 * 24  # 24 hours

################################################################################
    def __init__(self, mgr: WrestlingCollectionManager, _id: int, **kwargs) -> None:

        self._id: int = _id
        self._mgr: WrestlingCollectionManager = mgr
        self._user: LazyUser = LazyUser(self, kwargs.get("user_id"))

        self._cards: List[WrestlingCardCount] = kwargs.get("cards", [])

        self._pulls: int = kwargs.get("pulls", 0)
        self._cooldown: Optional[datetime] = kwargs.get("cooldown")

################################################################################
    @classmethod
    def new(cls: Type[CC], mgr: WrestlingCollectionManager, user_id: int) -> CC:

        new_data = mgr.bot.db.insert.wrestling_card_collection(mgr.guild_id, user_id)
        return cls(mgr, new_data[0], user_id=user_id)

################################################################################
    @classmethod
    def load(cls: Type[CC], mgr: WrestlingCollectionManager, data: Dict[str, Any]) -> CC:

        self: CC = cls.__new__(cls)

        self._id = data["id"]
        self._mgr = mgr
        self._user = LazyUser(self, data["user_id"])

        self._cards = [WrestlingCardCount.load(self, c) for c in data["cards"]]

        self._pulls = data["pulls"]
        self._cooldown = data["cooldown"]

        return self

################################################################################
    def __getitem__(self, card: WrestlingTradingCard) -> Optional[WrestlingCardCount]:

        return next((c for c in self._cards if c.card == card), None)

################################################################################
    def __contains__(self, item: WrestlingTradingCard) -> bool:

        if item is None:
            return False

        return item in [c.card for c in self._cards]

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
    def id(self) -> int:

        return self._id

################################################################################
    @property
    async def user(self) -> User:

        return await self._user.get()

################################################################################
    @property
    def owned_indexes(self) -> List[int]:

        return [c.card.index for c in self._cards]

################################################################################
    @property
    def remaining_pulls(self) -> int:

        return max(0, self.PULLS_PER_PERIOD - self._pulls)

    @remaining_pulls.setter
    def remaining_pulls(self, value: int) -> None:

        self._pulls = value
        self.update()

################################################################################
    @property
    def cooldown_dt(self) -> Optional[datetime]:

        return self._cooldown

    @cooldown_dt.setter
    def cooldown_dt(self, value: Optional[datetime]) -> None:

        self._cooldown = value
        self.update()

################################################################################
    @property
    def all_cards(self) -> List[WrestlingCardCount]:

        self._cards.sort(key=lambda c: c.card.index)
        return self._cards

    @property
    def common_cards(self) -> List[WrestlingCardCount]:

        return [c for c in self._cards if c.card.rarity == CardRarity.Common]

    @property
    def rare_cards(self) -> List[WrestlingCardCount]:

        return [c for c in self._cards if c.card.rarity == CardRarity.Rare]

    @property
    def very_rare_cards(self) -> List[WrestlingCardCount]:

        return [c for c in self._cards if c.card.rarity == CardRarity.Very_Rare]

    @property
    def mythic_cards(self) -> List[WrestlingCardCount]:

        return [c for c in self._cards if c.card.rarity == CardRarity.Mythic]

    @property
    def limited_cards(self) -> List[WrestlingCardCount]:

        return [c for c in self._cards if c.card.rarity == CardRarity.Limited]

################################################################################
    @property
    def current_trades(self) -> List[Trade]:

        return [
            t
            for t in self._mgr.current_trades
            if t._user.id == self._user.id or t._target.id == self._user.id
        ]

################################################################################
    def update(self) -> None:

        self.bot.db.update.wrestling_card_collection(self)

################################################################################
    def to_dict(self) -> Dict[str, Any]:

        return {
            "pulls": self._pulls,
            "cooldown": self._cooldown.isoformat() if self._cooldown is not None else None,
        }

################################################################################
    async def status(self) -> Embed:

        seasons_str = ""
        for season in Season:
            if season == Season.Season_Mixed:
                continue
            all_cards = [c for c in self._mgr.card_manager.all_cards if c.season == season]
            seasons_str += (
                f"{season.value}. {season.proper_name}: "
                f"`{len([c for c in self._cards if c.card.season == season])}/{len(all_cards)}`\n"
            )

        cooldown_str = (
            "__**Cooldown Reset**__\n"
            f"{U.format_dt(self.cooldown_dt)}\n"
        ) if self.cooldown_dt is not None else ""

        return U.make_embed(
            title=f"`{(await self.user).display_name}'s`\n __CRW Collection__",
            description=(
                f"[`{len(self.common_cards)}`] **Common Cards**\n"
                f"[`{len(self.rare_cards)}`] **Rare Cards**\n"
                f"[`{len(self.very_rare_cards)}`] **Very Rare Cards**\n"
                f"[`{len(self.mythic_cards)}`] **Mythic Cards**\n"
                f"[`{len(self.limited_cards)}`] **Limited Cards**\n\n"

                f"[`{len(self._cards)}`] **Total Cards**\n\n"
                
                f"[`{len(self.current_trades)}`] **Current Trades**\n\n"
                
                "__**Current Pulls**__\n"
                f"[`{self._pulls}/{self.PULLS_PER_PERIOD}`] pulls remaining\n\n"
                
                f"{cooldown_str}"
            ),
            thumbnail_url=BotImages.CRWCrown,
            fields=[
                EmbedField(
                    name="__Season Breakdown__",
                    value=seasons_str or "`No Cards in Collection`",
                    inline=False
                )
            ]
        )

################################################################################
    def _card_collection_strs(self, season: Season) -> List[str]:

        cards = [c for c in self._mgr.card_manager.all_cards if c.season == season]
        if not cards:
            return []

        card_strs = [f"__{season.proper_name}__"]
        for card in cards:
            qty = self[card]
            if qty is not None:
                # card_strs.append(f"{BotEmojis.CheckGreen} `{card.index}` {card.name} *(x{qty.qty})*")
                card_strs.append(f"✅ `{card.index}` **{card.name}** -*{card.rarity.proper_name}* *(x{qty.qty})*")
            else:
                # card_strs.append(f"{BotEmojis.CheckGray} `{card.index}` {card.name}")
                card_strs.append(f"❌ `{card.index}` **{card.name}** -*{card.rarity.proper_name}*")

        return card_strs

################################################################################
    async def _get_status_pages(self) -> List[Page]:

        card_strs = []
        for season in Season:
            if season == Season.Season_Mixed:
                continue
            card_strs.extend(self._card_collection_strs(season))

        pages = []
        chunks = [card_strs[i:i + 20] for i in range(0, len(card_strs), 20)]

        total_owned = sum(c.qty for c in self._cards)
        num_owned = len(self._cards)

        for chunk in chunks:
            embed = U.make_embed(
                title=f"`{(await self.user).display_name}'s`\n __Collection__",
                description="\n".join(chunk),
                thumbnail_url=BotImages.CRWCrown,
                footer_text=(
                    f"Total: {total_owned} | "
                    f"Unique: {num_owned}/{len(self._mgr.card_manager)}"
                )
            )
            pages.append(Page(embeds=[embed]))

        return pages

################################################################################
    async def menu(self, interaction: Interaction) -> None:

        pages = [await self.status()] + await self._get_status_pages()
        view = CardCollectionMenuView(interaction.user, self)

        frogginator = Frogginator(pages, self, custom_view=view)
        await frogginator.respond(interaction, ephemeral=True)

################################################################################
    def add_card(self, card: WrestlingTradingCard) -> None:

        count = self[card]
        if count is not None:
            count.qty += 1
        else:
            count = WrestlingCardCount.new(self, card)
            self._cards.append(count)

################################################################################
    async def initiate_trade(self, interaction: Interaction) -> None:

        modal = BasicTextModal(
            title="Enter Card ID(s)",
            attribute="Card ID(s)",
            example="eg. '069, 123, 164'",
            multiline=True,
            instructions=InstructionsInfo(
                placeholder="Enter the ID(s) of the card(s) you want to trade.",
                value="Enter the comma-separated card IDs you want to trade."
            )
        )

        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        card_ids = [int(i) for i in modal.value.split(",")]
        temp = card_ids.copy()
        p1_cards = []
        # Check to make sure all indexes are actually cards
        for idx in card_ids:
            card = self._mgr.card_manager.get_card_by_index(idx)
            if card is None:
                continue
            p1_cards.append(card)
            temp.remove(idx)

        if temp:
            await interaction.respond(
                embed=U.make_error(
                    title="Invalid Card ID(s)",
                    message=(
                        "The following card ID(s) do not match any cards in the bot:\n"
                        f"• {', '.join(str(i) for i in temp)}"
                    ),
                    solution="NICE TRY! 😈"
                )
                , ephemeral=True)
            return

        # Make sure that all cards are in the user's collection
        temp = card_ids.copy()
        p1_count_list = []
        for card in p1_cards:
            count = self[card]
            if count is None:
                continue
            p1_count_list.append(count)
            temp.remove(card.index)

        # If there were IDs that didn't match card they have in their collection,
        # then we need to tell them that.
        if temp:
            await interaction.respond(
                embed=U.make_error(
                    title="Invalid Card ID(s)",
                    message=(
                        "The following card ID(s) do not match any cards in your collection:\n"
                        f"• {', '.join(str(i) for i in temp)}"
                    ),
                    solution="NICE TRY! 😈"
                )
            )
            return

        card_str = "\n".join(f"- {c.card.index:03d}. {c.card.name}" for c in p1_count_list)
        prompt = U.make_embed(
            title="__Trade Cards__",
            description=(
                "Please mention the user you want to trade with.\n\n"

                "Here are the cards you want to trade:\n"
                f"{card_str}"
            ),
        )
        user = await U.listen_for(interaction, prompt, U.MentionableType.User)
        if user is None:
            return

        await self._dm_trade_confirm(interaction, user, p1_count_list)
        self._mgr.create_trade(interaction.user, user, card_ids)
        print("Trade initiated.")

    ################################################################################
    async def complete_trade(self, interaction: Interaction) -> None:

        assert self.current_trades, "No trades to complete."

        if len(self.current_trades) > 1:
            prompt = U.make_embed(
                title="__Complete Trade__",
                description=(
                    "Please select the trade you would like to complete."
                ),
            )
            view = FroggeSelectView(
                owner=interaction.user,
                options=[await t.select_option() for t in self.current_trades],
                return_interaction=True
            )

            await interaction.respond(embed=prompt, view=view)
            await view.wait()

            if not view.complete or view.value is False:
                # Remove Trade from system
                return

            trade_id, inter = view.value
            trade = self.get_trade(trade_id)
            interaction = inter
        else:
            trade = self.current_trades[0]

        await trade.complete(interaction)

################################################################################
    def get_trade(self, trade_id: str) -> Optional[Trade]:

        return next((t for t in self.current_trades if t.id == trade_id), None)

################################################################################
    @staticmethod
    def _trade_card_str(card_list: List[WrestlingCardCount]) -> str:

        return "\n".join(f"- {c.card.index:03d}. {c.card.name}" for c in card_list)

################################################################################
    async def _dm_trade_confirm(self, interaction: Interaction, user: User, card_list: List[WrestlingCardCount]) -> None:

        prompt = U.make_embed(
            title="__Trade Request__",
            description=(
                f"**{(await self.user).mention} has requested to trade the following cards with you:**\n\n"

                f"{self._trade_card_str(card_list)}\n\n"

                f"To Complete the Trade Follow the Instructions below\n\n"

                f"Click on the link below and enter your Collection\n\n"

                f"{interaction.channel.mention}\n\n"

                f"Once in your collection A new button should be visible to 'Accept Trade'. Click on this and follow the Prompts.\n\n"

            ),
        )

        try:
            await user.send(embed=prompt)
        except Forbidden:
            error = U.make_error(
                title="Trade Request Failed",
                message=(
                    f"Could not send a trade request to {user.mention} because they have DMs disabled."
                ),
                solution="Enable DMs and try again."
            )
            await interaction.respond(embed=error, ephemeral=True)
        except NotFound:
            error = U.make_error(
                title="Trade Request Failed",
                message=(
                    f"Could not send a trade request to {user.mention} because they are not in any mutual servers."
                ),
                solution="Join a mutual server and try again."
            )
            await interaction.respond(embed=error, ephemeral=True)

################################################################################
    def remove_card_by_index(self, index: int) -> None:

        count = next((c for c in self._cards if c.card.index == int(index)))
        if count.qty == 1:
            count.delete()
        else:
            count.qty -= 1

################################################################################
    def add_card_by_index(self, index: int) -> None:

        card = self._mgr.card_manager.get_card_by_index(index)
        self.add_card(card)

################################################################################
    async def display_card(self, interaction: Interaction) -> None:

        modal = BasicNumberModal(
            title="Enter Card ID",
            attribute="Card ID",
            example="eg. '069'",
            max_length=4,
        )
        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        card_idx = modal.value

        if card_idx not in self.owned_indexes:
            await interaction.respond("Card not owned :(", ephemeral=True)
            return

        card = self._mgr.card_manager.get_card_by_index(card_idx)
        embed = U.make_embed(
            title=f"{card.name} {card.rarity.stars}",
            description=f"**Quote**:\n {U.split_string(card.description,35)}\n",
            fields=[
                EmbedField(
                    name="__Card ID__",
                    value=f"**{card.index}**",
                    inline=True
                ),
                EmbedField(
                    name="__Rarity__",
                    value=f"**{card.rarity.proper_name}**",
                    inline=True
                ),
            ],
            image_url=card.image,
            color=card.rarity.color
        )
        await interaction.respond(embed=embed, ephemeral=True)

################################################################################
    def is_eligible_for_pull(self) -> bool:

        if self._pulls <= 0:
            if self._cooldown is not None and self._cooldown <= datetime.now():
                self.reset_cooldown()
            else:
                return False

        return True

################################################################################
    def handle_pull(self) -> None:

        self._pulls -= 1
        if self._cooldown is None:
            self._cooldown = datetime.now() + timedelta(seconds=self.COOLDOWN_SECONDS)
        self.update()

################################################################################
    def reset_cooldown(self) -> None:

        self._cooldown = None
        self._pulls = self.PULLS_PER_PERIOD
        self.update()

################################################################################
