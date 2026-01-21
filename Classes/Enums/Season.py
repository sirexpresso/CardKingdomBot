from typing import List

from discord import SelectOption

from ._Enum import FroggeEnum
################################################################################
__all__ = ("Season",)
################################################################################
class Season(FroggeEnum):

    Season_Mixed = -1
    Season_One = 0
    Season_Two = 1
    Season_Three = 2
    Season_Four = 3

################################################################################
    @classmethod
    def select_options(cls) -> List[SelectOption]:

        return [x.select_option for x in cls if x != cls.Season_Mixed]

################################################################################
    @property
    def proper_name(self) -> str:

        return self.name.replace("_", " ").title()
    
################################################################################
    