from __future__ import annotations

import os

from discord import Intents
from dotenv import load_dotenv

from Classes.Core.Bot import CWTBot
################################################################################

load_dotenv()
DEBUG = os.getenv("DEBUG") == "True"

################################################################################

bot = CWTBot(
    description="I'm a Bot!",
    intents=Intents.all(),
    debug_guilds=[
        1161840257776500787,  # Card Kingdom
    ] if DEBUG else None
)

################################################################################

for filename in os.listdir("Cogs"):
    if filename.endswith(".py") and filename != "__init__.py":
        bot.load_extension(f"Cogs.{filename[:-3]}")

################################################################################

token = os.getenv(("DEBUG" if DEBUG else "DISCORD") + "_TOKEN")
bot.run(token)

################################################################################
