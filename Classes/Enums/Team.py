from ._Enum import FroggeEnum
################################################################################
__all__ = ("Team",)
################################################################################
class Team(FroggeEnum):

    NoTeam = 0
    Limsa = 1
    Gridania = 2
    Uldah = 3
    Ishgard = 4
    Kugane = 5
    Sharlayan = 6
    Azim_Steppe = 7
    Garlemald = 8
    Valnain = 9
    DomaA = 10
    DomaB = 11
    Ala_Mhigo = 12
    Tural = 13
    Bozja = 14
    Radz_at_Han = 15
    Free_Agent = 16
    DomaC = 17
    Alexandria = 18


################################################################################
    @property
    def proper_name(self) -> str:

        if self.value == 0:
            return "No Team"
        elif self.value == 1:
            return "Limsa Lominsa Barracudas"
        elif self.value == 2:
            return "Gridania Greenswrath"
        elif self.value == 3:
            return "Uldah High Rollers"
        elif self.value == 4:
            return "Ishgard Sky Strikers"
        elif self.value == 5:
            return "Kugane Daigoros"
        elif self.value == 6:
            return "Sharlayan Archon Aces"
        elif self.value == 7:
            return "Azim Steppe Naadominators"
        elif self.value == 8:
            return "Garlemald Ceruleum Knights"
        elif self.value == 9:
            return "Valnain Red Comets"
        elif self.value == 10:
            return "Doma Nine-Tails"
        elif self.value == 11:
            return "Doma Rising Stars"
        elif self.value == 12:
            return "Ala Mhigo Liberators"
        elif self.value == 13:
            return "Tuliyollal Vidraal"
        elif self.value == 14:
            return "Bozja Manatriggers"
        elif self.value == 15:
            return "Radz-at-Han Radiance"
        elif self.value == 16:
            return "Free Agent Union"
        elif self.value == 17:
            return "Doma Auspices"
        elif self.value == 18:
            return "Rose Knights of Alexandria"

        return self.name.replace("_", " ").title()
    
################################################################################
    