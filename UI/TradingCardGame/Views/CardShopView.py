from __future__ import annotations

from typing import TYPE_CHECKING, Union

from discord import User, Interaction, ButtonStyle

from UI.Common import FroggeView, FroggeButton, ConfirmCancelView, BasicNumberModal
from Utilities import Utilities as U

if TYPE_CHECKING:
    from Classes import CardCollection, WrestlingCardCollection
################################################################################

__all__ = ("CardShopView",)

################################################################################
class CardShopView(FroggeView):

    def __init__(self, owner: User, parent: Union[CardCollection, WrestlingCardCollection]):

        super().__init__(owner, parent)

        has_cooldown = parent.cooldown_dt is not None
        can_refresh = parent.currency >= parent.COOLDOWN_REFRESH_COST and has_cooldown

        self.add_item(RefreshCooldownButton(disabled=not can_refresh))
        self.add_item(RedeemCardButton())
        self.add_item(BreakdownCardButton())
        self.add_item(ShardInfoButton())
        self.add_item(JackpotInfoButton())

################################################################################
class RefreshCooldownButton(FroggeButton):

    def __init__(self, disabled: bool = False):

        super().__init__(
            style=ButtonStyle.success,
            label=f"Refresh Cooldown",
            disabled=disabled,
            row=0
        )

    async def callback(self, interaction: Interaction) -> None:

        collection = self.view.ctx
        collection._currency -= collection.COOLDOWN_REFRESH_COST  # reset_cooldown() calls update(), saving this
        collection.reset_cooldown()

        embed = collection.shop_status()
        await self.view.edit_message_helper(
            interaction,
            embed=embed,
            view=CardShopView(interaction.user, collection)
        )

################################################################################
class RedeemCardButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.primary,
            label="Redeem Card",
            disabled=False,
            row=0
        )

    async def callback(self, interaction: Interaction) -> None:

        collection = self.view.ctx

        modal = BasicNumberModal(
            title="Redeem Card",
            attribute="Card ID",
            example="eg. '069'",
            max_length=4,
        )
        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        card_idx = modal.value
        card = collection.card_manager.get_card_by_index(card_idx)

        if card is None:
            await interaction.respond(
                embed=U.make_error(
                    title="Card Not Found",
                    message=f"No card with ID `{card_idx}` exists.",
                    solution="Check the card ID and try again."
                ),
                ephemeral=True
            )
            return

        cost = card.rarity.redeem_cost
        if collection.currency < cost:
            await interaction.respond(
                embed=U.make_error(
                    title="Not Enough Card Shards",
                    message=(
                        f"**{card.propername}** *({card.rarity.proper_name})* costs "
                        f"`{cost} ⚡` to redeem.\n"
                        f"You only have `{collection.currency} ⚡`."
                    ),
                    solution="Break down more cards to earn Card Shards."
                ),
                ephemeral=True
            )
            return

        confirm_embed = U.make_embed(
            title="__Redeem Card__",
            description=(
                f"**{card.propername}** *({card.rarity.proper_name})*\n\n"
                f"This will cost **{cost} ⚡ Card Shards**.\n"
                f"⚡ **Your Balance:** `{collection.currency}` → `{collection.currency - cost}`\n\n"
                f"*Are you sure?*"
            ),
            color=card.rarity.color,
        )
        confirm_view = ConfirmCancelView(interaction.user, return_interaction=True)
        await interaction.respond(embed=confirm_embed, view=confirm_view, ephemeral=True)
        await confirm_view.wait()

        if not confirm_view.complete or confirm_view.value is False:
            return

        _, confirm_interaction = confirm_view.value
        collection.add_card(card)
        collection.currency -= cost

        await confirm_interaction.respond(
            embed=U.make_embed(
                title="Card Redeemed!",
                description=(
                    f"**{card.propername}** has been added to your collection!\n"
                    f"⚡ **New Balance:** `{collection.currency}`"
                ),
                color=card.rarity.color,
            ),
            ephemeral=True
        )

################################################################################
class BreakdownCardButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.danger,
            label="Breakdown Card",
            disabled=False,
            row=1
        )

    async def callback(self, interaction: Interaction) -> None:

        await self.view.ctx.breakdown_card(interaction)

################################################################################
class ShardInfoButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.secondary,
            label="Card Shard Info",
            disabled=False,
            row=1
        )

    async def callback(self, interaction: Interaction) -> None:

        embed = self.view.ctx.shard_info()
        await interaction.respond(embed=embed, ephemeral=True)

################################################################################
class JackpotInfoButton(FroggeButton):

    def __init__(self):

        super().__init__(
            style=ButtonStyle.secondary,
            label="🎰 Blackjaque's Jackpot",
            disabled=False,
            row=2
        )

    async def callback(self, interaction: Interaction) -> None:

        embed = self.view.ctx.jackpot_status()
        await interaction.respond(embed=embed, ephemeral=True)

################################################################################
