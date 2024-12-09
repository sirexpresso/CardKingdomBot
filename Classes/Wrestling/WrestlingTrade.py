from __future__ import annotations

from uuid import uuid4
from datetime import datetime
from typing import TYPE_CHECKING, List

from discord import User, SelectOption, Interaction, Forbidden

from Classes.Core.LazyLoadable import LazyUser
from UI.Common import BasicTextModal, InstructionsInfo, ConfirmCancelView
from Utilities import Utilities as U

if TYPE_CHECKING:
    from Classes import GuildData
    from Classes.Wrestling import WrestlingCollectionManager
################################################################################

__all__ = ("Trade", )

################################################################################
class Trade:

    __slots__ = (
        "_id",
        "_mgr",
        "_user",
        "_target",
        "_offer",
        "_dt",
    )

################################################################################
    def __init__(self, mgr: WrestlingCollectionManager, user_id: int, target_id: int, offer: List[int]) -> None:

        self._id: str = uuid4().hex
        self._mgr: WrestlingCollectionManager = mgr

        self._user: LazyUser = LazyUser(self, user_id)
        self._target: LazyUser = LazyUser(self, target_id)

        self._offer: List[int] = offer
        self._dt: datetime = datetime.now()

################################################################################
    def __eq__(self, other: Trade) -> bool:

        return self.id == other.id

################################################################################
    @property
    def id(self) -> str:

        return self._id

################################################################################
    @property
    def guild(self) -> GuildData:

        return self._mgr.guild

################################################################################
    @property
    async def user(self) -> User:

        return await self._user.get()

################################################################################
    @property
    async def target(self) -> User:

        return await self._target.get()

################################################################################
    @property
    def offer(self) -> List[int]:

        return self._offer

################################################################################
    @property
    def create_dt(self) -> datetime:

        return self._dt

################################################################################
    async def select_option(self) -> SelectOption:

        return SelectOption(
            label=f"{(await self.user).display_name} -> {(await self.target).display_name}",
            value=self.id,
            description=f"{len(self.offer)} cards",
        )

################################################################################
    async def complete(self, interaction: Interaction) -> None:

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
        p2_cards = []
        # Check to make sure all indexes are actually cards
        for idx in card_ids:
            card = self._mgr.card_manager.get_card_by_index(idx)
            if card is None:
                continue
            p2_cards.append(card)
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
            )
            return

        # Make sure that all cards are in the user's collection
        temp = card_ids.copy()
        count_list = []
        collection = self._mgr[self._target.id]
        for card in p2_cards:
            count = collection[card]
            if count is None:
                continue
            count_list.append(count)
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

        offer_cards = [self._mgr.card_manager.get_card_by_index(idx) for idx in self.offer]
        offer_str = "\n".join(f"- {c.index:03d}. {c.name}" for c in offer_cards)
        card_str = "\n".join(f"- {c.card.index:03d}. {c.card.name}" for c in count_list)
        user = await self.user
        target = await self.target
        prompt = U.make_embed(
            author_text=target.display_name,
            author_icon=target.display_avatar.url,
            title="__Trade Cards__",
            description=(
                f"{user.display_name} has asked you to confirm a trade.\n\n"

                "Please confirm the following trade.\n\n"

                "Here are the cards you want to trade:\n"
                f"{card_str}\n\n"

                "Here are the cards you will receive:\n"
                f"{offer_str}"
            ),
        )
        view = ConfirmCancelView(interaction.user)

        await interaction.respond(embed=prompt, view=view, ephemeral=True)
        await view.wait()

        if not view.complete or view.value is False:
            # Trade Cancelled
            return

        user_coll = self._mgr[self._user.id]
        target_coll = self._mgr[self._target.id]

        # Trade the cards
        for c in self.offer:
            user_coll.remove_card_by_index(c)
            target_coll.add_card_by_index(c)

        for c in p2_cards:
            target_coll.remove_card_by_index(c.index)
            user_coll.add_card(c)

        # Remove Trade from System
        self._mgr._trades.remove(self)

        confirm = U.make_embed(
            title="Trade Completed",
            description=(
                "The trade has been completed successfully.\n\n"

                f"{(await self.user).display_name} has traded the following cards:\n"
                f"{offer_str}\n\n"
                
                f"**To** \n\n"
                
                f"{(await self.target).display_name} for these cards:\n"
                f"{card_str}\n\n"

            )
        )
        await interaction.respond(embed=confirm)

        log_channel = await self._mgr._mgr.log_channel

        try:
            await log_channel.send(embed=confirm)
        except Forbidden:
            error = U.make_error(
                title="Ooops!",
                message=(
                    "The trade has been completed successfully but I could "
                    "not log it in the log channel."
                ),
                solution=(
                    "Please notify Staff to correct my permissions to send "
                    "messages in the log channel."
                )
            )
            await interaction.respond(embed=error)

################################################################################
