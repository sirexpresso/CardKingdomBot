from discord import Colour
from ._Enum import FroggeEnum
################################################################################
__all__ = ("CardRarity",)
################################################################################
class CardRarity(FroggeEnum):

    Common = 0
    Rare = 1
    Very_Rare = 2
    Mythic = 3
    Limited = 4

################################################################################
    @property
    def proper_name(self) -> str:

        return self.name.replace("_", " ").title()
    
################################################################################
    @property
    def stars(self) -> str:

        return "★" * self.value

################################################################################
    @property
    def color(self) -> Colour:

        match self:
            case CardRarity.Common:
                return Colour.dark_grey()
            case CardRarity.Rare:
                return Colour.blue()
            case CardRarity.Very_Rare:
                return Colour.red()
            case CardRarity.Mythic:
                return Colour.purple()
            case CardRarity.Limited:
                return Colour.gold()
            case _:
                return Colour(0x4ABC23)

################################################################################
