from __future__ import annotations
from Assets import BotImages

from typing import TYPE_CHECKING, Any, Dict, Optional, Union, List

from discord import Guild, NotFound, Role, Member, User, Emoji, Message, SelectOption, Interaction
from discord.abc import GuildChannel

from Classes.Blitzball import BlitzballManager
from Classes.Wrestling import WrestlingManager
from UI.Common import FroggeSelectView
from Utilities import Utilities as U
from logger import log

if TYPE_CHECKING:
    from Classes import CWTBot
################################################################################

__all__ = ("GuildData",)

################################################################################
class GuildData:

    __slots__ = (
        "_state",
        "_parent",
        "_blitzball_mgr",
        "_wrestling_mgr",
    )

################################################################################
    def __init__(self, bot: CWTBot, parent: Guild):

        self._state: CWTBot = bot
        self._parent: Guild = parent

        self._blitzball_mgr: BlitzballManager = BlitzballManager(self)
        self._wrestling_mgr: WrestlingManager = WrestlingManager(self)

################################################################################
    async def load_all(self, payload: Dict[str, Any]) -> None:

        self._blitzball_mgr.load_all(payload["tcg_manager"])
        self._wrestling_mgr.load_all(payload["wrestling_manager"])

################################################################################
    @property
    def bot(self) -> CWTBot:

        return self._state

################################################################################
    @property
    def parent(self) -> Guild:

        return self._parent

################################################################################
    @property
    def guild_id(self) -> int:

        return self._parent.id

################################################################################
    @property
    def name(self) -> str:

        return self._parent.name

################################################################################
    @property
    def blitzball_manager(self) -> BlitzballManager:

        return self._blitzball_mgr

################################################################################
    @property
    def wrestling_manager(self) -> WrestlingManager:

        return self._wrestling_mgr

################################################################################
    async def get_or_fetch_channel(self, channel_id: Optional[int]) -> Optional[GuildChannel]:

        log.debug(self, f"Fetching Channel: {channel_id}")

        if channel_id is None:
            return

        if channel := self.parent.get_channel(channel_id):
            log.debug(self, f"Channel Gotten: {channel.name}")
            return channel

        try:
            channel = await self.parent.fetch_channel(channel_id)
        except NotFound:
            return
        else:
            log.debug(self, f"Channel Fetched: {channel.name}")
            return channel

################################################################################
    async def get_or_fetch_role(self, role_id: Optional[int]) -> Optional[Role]:

        log.debug(self, f"Fetching Role: {role_id}")

        if role_id is None:
            return

        if role := self.parent.get_role(role_id):
            log.debug(self, f"Role Gotten: {role.name}")
            return role

        try:
            role = await self.parent._fetch_role(role_id)
        except NotFound:
            return
        else:
            # log.debug(self, f"Role Fetched: {role.name}")
            return role

################################################################################
    async def get_or_fetch_member(self, user_id: int) -> Optional[Member]:

        log.debug(self, f"Fetching Member: {user_id}")

        if member := self.parent.get_member(user_id):
            log.debug(self, f"Member Gotten: {member.display_name}")
            return member

        try:
            member = await self.parent.fetch_member(user_id)
        except NotFound:
            return
        else:
            log.debug(self, f"Member Fetched: {member.display_name}")
            return member

################################################################################
    async def get_or_fetch_member_or_user(self, user_id: int) -> Optional[Union[Member, User]]:

        log.debug(self, f"Fetching Member or User: {user_id}")

        if member := await self.get_or_fetch_member(user_id):
            return member

        if user := self._state.get_user(user_id):
            log.debug(self, f"User Gotten: {user.name}")
            return user

        try:
            user = await self._state.fetch_user(user_id)
        except NotFound:
            return
        else:
            log.debug(self, f"User Fetched: {user.name}")
            return user

################################################################################
    async def get_or_fetch_emoji(self, emoji_id: int) -> Optional[Emoji]:

        log.debug(self, f"Fetching Emoji: {emoji_id}")

        for emoji in self.parent.emojis:
            if emoji.id == emoji_id:
                return emoji

        try:
            return await self.parent.fetch_emoji(emoji_id)
        except NotFound:
            return

################################################################################
    async def get_or_fetch_message(self, message_url: Optional[str]) -> Optional[Message]:

        log.debug(self, f"Fetching Message: {message_url}")

        if message_url is None:
            return

        url_parts = message_url.split("/")

        if message := self.bot.get_message(int(url_parts[-1])):
            return message

        if channel := await self.get_or_fetch_channel(int(url_parts[-2])):
            try:
                return await channel.fetch_message(int(url_parts[-1]))  # type: ignore
            except NotFound:
                return

# ################################################################################
#     async def member_left(self, member: Member) -> None:
#
#         await self.profile_manager.member_left(member)
#
################################################################################
    def get_role_options(self) -> List[SelectOption]:

        return [
            SelectOption(
                label=role.name,
                value=str(role.id)
            )
            for role in reversed(self.parent.roles)
        ]

################################################################################
    async def check_completion_menu(self, interaction: Interaction) -> None:

        options = [
            SelectOption(
                label="Blitzball",
                value="EBL"
            ),
            SelectOption(
                label="Wrestling",
                value="CRW"
            )
        ]

        prompt = U.make_embed(
            title="What League?",
            description="Please select what league you are checking completion for.",
            image_url=BotImages.CardKingdom,
        )
        view = FroggeSelectView(interaction.user, options)

        await interaction.respond(embed=prompt, view=view)
        await view.wait()

        if not view.complete or view.value is False:
            return

        if view.value == "EBL":
            await self.check_blitzball_completion(interaction)
        elif view.value == "CRW":
            await self.check_wrestling_completion(interaction)

################################################################################
    async def check_wrestling_completion(self, interaction: Interaction):

       # prompt = U.make_error(
         #   title="sorry...",
          #  message="this feature is not implemented yet...",
           # solution="please try again later."
       # )

        #await interaction.respond(embed=prompt)
        await self.wrestling_manager.check_completion(interaction)#return

################################################################################
    async def check_blitzball_completion(self, interaction: Interaction):

        await self.blitzball_manager.check_completion(interaction)

################################################################################
    async def check_password(self, interaction: Interaction, pw:str) -> None:

        result = await self.blitzball_manager.enter_password(interaction, pw)
        if result:
            return

        result = await self.wrestling_manager.enter_password(interaction, pw)
        if result:
            return

        error = U.make_error(
            title="Invalid Password",
            message="The password you entered is invalid.",
            solution="Please try again. ♥"
        )
        await interaction.respond(embed=error, ephemeral=True)

################################################################################