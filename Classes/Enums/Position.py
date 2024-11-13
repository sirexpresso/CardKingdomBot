from ._Enum import FroggeEnum
################################################################################
__all__ = ("Position",)
################################################################################
class Position(FroggeEnum):

    Face = 1
    Heel = 2
    Ring_Staff = 3
    Management = 4
    Other = 0


################################################################################
    @property
    def proper_name(self) -> str:
        if self.value == 1:
            return "Face"
        elif self.value == 2:
            return "Heel"
        elif self.value == 3:
            return "Ring Staff"
        elif self.value == 4:
            return "Management"
        elif self.value == 0:
            return "other"

        return self.name.replace("_", " ").title()

################################################################################

