from datetime import datetime

import pytz

################################################################################

__all__ = ("chicago_now",)

_CHICAGO_TZ = pytz.timezone("US/Central")

def chicago_now() -> datetime:
    """Return the current naive datetime in Chicago local time (US/Central)."""
    return datetime.now(tz=_CHICAGO_TZ).replace(tzinfo=None)
