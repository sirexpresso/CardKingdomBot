from __future__ import annotations

from typing import TYPE_CHECKING, Dict, Any, List, TypeVar, Type

from discord import SelectOption, Interaction
from Utilities import Utilities as U
from UI.Common import ConfirmCancelView

if TYPE_CHECKING:
    from Classes import WrestlingLimitedManager, CWTBot
################################################################################

__all__ = ("WrestlingCardPassword",)

PC = TypeVar("PC", bound="PrizeCard")

################################################################################
class WrestlingCardPassword:

    __slots__ = (
        "_id",
        "_mgr",
        "_indexes",
        "_pw",
    )

################################################################################
    def __init__(self, mgr: WrestlingLimitedManager, _id: int, **kwargs) -> None:

        self._id: int = _id
        self._mgr: WrestlingLimitedManager = mgr

        self._indexes: List[int] = kwargs.get("indexes")
        self._pw: str = kwargs.get("password")

################################################################################
    @classmethod
    def new(cls: Type[PC], mgr: WrestlingLimitedManager, indexes: List[int], pw: str) -> PC:

        new_data = mgr.bot.db.insert.wrestling_card_password(mgr.guild_id, indexes, pw)
        return cls(mgr, new_data[0], indexes=indexes, password=pw)

################################################################################
    @classmethod
    def load(cls: Type[PC], mgr: WrestlingLimitedManager, data: Dict[str, Any]) -> PC:

        return cls(
            mgr=mgr,
            _id=data["id"],
            indexes=data["indexes"],
            password=data["password"],
        )

################################################################################
    def __eq__(self, other: WrestlingCardPassword) -> bool:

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
    def password(self) -> str:

        return self._pw

################################################################################
    @property
    def indexes(self) -> List[int]:

        return self._indexes

################################################################################
    def delete(self) -> None:

        self.bot.db.delete.card_password(self.id)
        self._mgr._passwords.remove(self)

################################################################################
    def select_option(self) -> SelectOption:

        return SelectOption(
            label=", ".join(map(str, self.indexes)),
            value=str(self.id),
            description=f"PW: {self.password}",
        )

################################################################################
    async def remove(self, interaction: Interaction) -> None:

        confirm = U.make_embed(
            title="Remove Password",
            description=(
                f"Are you sure you want to remove the password for "
                f"indexes: {', '.join(map(str, self.indexes))}?"
            )
        )
        view = ConfirmCancelView(interaction.user)

        await interaction.respond(embed=confirm, view=view)
        await view.wait()

        if not view.complete or view.value is False:
            return

        self.delete()

################################################################################
