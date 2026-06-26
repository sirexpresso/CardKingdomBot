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
    def breakdown_value(self) -> int:

        match self:
            case CardRarity.Common:
                return 1
            case CardRarity.Rare:
                return 3
            case CardRarity.Very_Rare:
                return 10
            case CardRarity.Mythic:
                return 30
            case CardRarity.Limited:
                return 100
            case _:
                return 0

################################################################################
    @property
    def redeem_cost(self) -> int:

        match self:
            case CardRarity.Common:
                return 15
            case CardRarity.Rare:
                return 50
            case CardRarity.Very_Rare:
                return 200
            case CardRarity.Mythic:
                return 750
            case CardRarity.Limited:
                return 2500
            case _:
                return 0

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
