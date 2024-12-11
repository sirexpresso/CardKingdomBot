from __future__ import annotations

from typing import TYPE_CHECKING, Optional, Type, TypeVar, Any, Dict

from discord import Embed, Interaction, SelectOption

from Classes.Enums import CardRarity, Season, Faction
from Classes.Enums.Faction import Faction
from UI.Common import BasicTextModal, FroggeSelectView, BasicNumberModal, ConfirmCancelView
from UI.TradingCardGame import TradingCardStatusView
from Utilities import Utilities as U

if TYPE_CHECKING:
    from Classes import CWTBot
    from Classes.Wrestling import WrestlingCardManager
################################################################################

__all__ = ("WrestlingTradingCard", )

TC = TypeVar("TC", bound="WrestlingTradingCard")

################################################################################
class WrestlingTradingCard:

    __slots__ = (
        "_id",
        "_mgr",
        "_name",
        "_rarity",
        "_season",
        "_description",
        "_index",
        "_image",
        "_faction",
    )

################################################################################
    def __init__(self, mgr: WrestlingCardManager, _id: int, **kwargs) -> None:

        self._id: int = _id
        self._mgr: WrestlingCardManager = mgr
        self._index: int = kwargs.pop("index")

        self._name: Optional[str] = kwargs.get("name")
        self._rarity: CardRarity = kwargs.get("rarity", CardRarity.Common)

        if isinstance(kwargs.get("season"), int):
            kwargs["season"] = Season(kwargs["season"])
        self._season: Season = kwargs.get("season", Season.Season_Two)

        self._description: Optional[str] = kwargs.get("description")
        self._image: Optional[str] = kwargs.get("image")

        if isinstance(kwargs.get("faction"), int):
            kwargs["faction"] = Faction(kwargs["faction"])
        self._faction: Optional[Faction] = kwargs.get("faction", Faction.Other)

################################################################################
    @classmethod
    def new(cls: Type[TC], mgr: WrestlingCardManager, **kwargs) -> TC:

        new_data = mgr.bot.db.insert.wrestling_trading_card(mgr.guild_id, **kwargs)
        return cls(mgr, new_data[0], index=kwargs.pop("index", new_data[1]), **kwargs)

################################################################################
    @classmethod
    def load(cls: Type[TC], mgr: WrestlingCardManager, data: Dict[str, Any]) -> TC:

        return cls(
            mgr=mgr,
            _id=data["id"],
            index=data["index"],
            name=data["name"],
            rarity=CardRarity(data["rarity"]),
            season=Season(data["season"]),
            description=data["description"],
            image=data["image"],
            faction=Faction(data["faction"]) if data["faction"] is not None else None,
        )

################################################################################
    def __eq__(self, card: WrestlingTradingCard) -> bool:

        return self.id == card.id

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
    def name(self) -> Optional[str]:

        return self._name

    @name.setter
    def name(self, value: str) -> None:

        self._name = value
        self.update()


    @property
    def propername(self) -> str:
        if self.name is None:
            return "Unknown"
        return f"{self.name} {self.rarity.stars}"

################################################################################
    @property
    def rarity(self) -> CardRarity:

        return self._rarity

    @rarity.setter
    def rarity(self, value: CardRarity) -> None:

        self._rarity = value
        self.update()

################################################################################
    @property
    def season(self) -> Season:

        return self._season

    @season.setter
    def season(self, value: Season) -> None:

        self._season = value
        self.update()

################################################################################
    @property
    def description(self) -> Optional[str]:

        return self._description

    @description.setter
    def description(self, value: str) -> None:

        self._description = value
        self.update()

################################################################################
    @property
    def index(self) -> int:

        return self._index

    @index.setter
    def index(self, value: int) -> None:

        self._index = value
        self.update()

################################################################################
    @property
    def image(self) -> Optional[str]:

        return self._image

    @image.setter
    def image(self, value: Optional[str]) -> None:

        self._image = value
        self.update()

################################################################################
    @property
    def faction(self) -> Optional[Faction]:

        return self._faction

    @faction.setter
    def faction(self, value: Faction) -> None:

        self._faction = value
        self.update()

################################################################################
    def update(self) -> None:

        self.bot.db.update.wrestling_trading_card(self)

################################################################################
    def to_dict(self) -> Dict[str, Any]:

        return {
            "index": self._index,
            "name": self._name,
            "rarity": self._rarity.value,
            "season": self._season.value,
            "description": self._description,
            "image": self.image,
            "faction": self.faction.value if self.faction is not None else None,
        }

################################################################################
    def delete(self) -> None:

        self.bot.db.delete.wrestling_trading_card(self.id)
        self._mgr.all_cards.remove(self)

################################################################################
    def status(self) -> Embed:

        return U.make_embed(
            title=f"__Card Status__",
            description=(
                f"**Name:** `{self.name} {self.rarity.stars}`\n"
                f"**Rarity:** `{self.rarity.proper_name}`\n"
                f"**Season:** `{self.season.proper_name}`\n"
                f"**Faction:** `{self.faction.proper_name if self.faction is not None else 'Not Set'}`\n"
                f"**Description:**\n```{self.description}```"
            ),
            footer_text=f"Card Index: {self.index:03d}",
            image_url=self.image
        )

################################################################################
    async def menu(self, interaction: Interaction) -> None:

        embed = self.status()
        view = TradingCardStatusView(interaction.user, self)

        await interaction.respond(embed=embed, view=view)
        await view.wait()

################################################################################
    async def set_name(self, interaction: Interaction) -> None:

        modal = BasicTextModal(
            title="Set Card Name",
            attribute="Name",
            cur_val=self.name,
            example="Ex. 'Tidus'",
            max_length=50,
        )

        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        self.name = modal.value

################################################################################
    async def set_rarity(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="Set Card Rarity",
            description=(
                "Please select the rarity you would like to set for this card."
            )
        )
        view = FroggeSelectView(interaction.user, CardRarity.select_options())

        await interaction.respond(embed=prompt, view=view)
        await view.wait()

        if not view.complete or view.value is False:
            return

        self.rarity = CardRarity(int(view.value))

################################################################################
    async def set_season(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="Set Card Season",
            description=(
                "Please select the season you would like to set for this card."
            )
        )
        view = FroggeSelectView(interaction.user, Season.select_options())

        await interaction.respond(embed=prompt, view=view)
        await view.wait()

        if not view.complete or view.value is False:
            return

        self.season = Season(int(view.value))

################################################################################
    async def set_description(self, interaction: Interaction) -> None:

        modal = BasicTextModal(
            title="Set Card Description",
            attribute="Description",
            cur_val=self.description,
            example="Ex. 'This is a card description.'",
            max_length=200,
        )

        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        self.description = modal.value

################################################################################
    async def set_index(self, interaction: Interaction) -> None:

        modal = BasicNumberModal(
            title="Set Card Index",
            attribute="Index",
            example="Ex. '001'",
            max_length=4,
        )

        await interaction.response.send_modal(modal)
        await modal.wait()

        if not modal.complete:
            return

        if self._mgr._does_index_exist(modal.value):
            error = U.make_error(
                title="Invalid Index",
                message=(
                    "The index you provided is already in use by another card."
                ),
                solution="Please provide a different index."
            )
            await interaction.respond(embed=error, ephemeral=True)
            return

        self.index = modal.value

################################################################################
    async def set_faction(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="Set Card Faction",
            description=(
                "Please select the Faction you would like to set for this card."
            )
        )
        view = FroggeSelectView(interaction.user, Faction.select_options())

        await interaction.respond(embed=prompt, view=view)
        await view.wait()

        if not view.complete or view.value is False:
            return

        self.faction = Faction(int(view.value))

################################################################################
    async def set_image(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="Set Card Image",
            description=(
                "Please upload an image you would like to set for this card."
            )
        )
        image_url = await U.wait_for_image(interaction, prompt)
        if image_url is None:
            return

        self.image = image_url

################################################################################
    async def remove_image(self, interaction: Interaction) -> None:

        self.image = None
        await interaction.edit()

################################################################################
    async def remove(self, interaction: Interaction) -> None:

        prompt = U.make_embed(
            title="Remove Card",
            description=(
                "Are you sure you want to remove this card?"
            )
        )
        view = ConfirmCancelView(interaction.user)

        await interaction.respond(embed=prompt, view=view)
        await view.wait()

        if not view.complete or view.value is False:
            return

        self.delete()

################################################################################
    def select_option(self) -> SelectOption:

        return SelectOption(
            label=f"{self.name} {self.rarity.stars}",
            value=str(self.id),
            description=f"ID: {self.index:03d} ({self.rarity.proper_name})"
        )

################################################################################
