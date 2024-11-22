from __future__ import annotations

import os
import tracemalloc
from discord import Bot, TextChannel
from typing import TYPE_CHECKING
from discord import Attachment
import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv
from logger import log
import json

from .GuildManager import GuildManager
from Classes.Database import Database

if TYPE_CHECKING:
    from Classes import GuildData
################################################################################

__slots__ = ("CWTBot",)

################################################################################
class CWTBot(Bot):

    __slots__ = (
        "_database",
        "_guild_mgr",
        "_img_dump",
    )

    IMAGE_DUMP_ID = 1161840258963488919

################################################################################
    def __init__(self, *args, **kwargs) -> None:

        super().__init__(*args, **kwargs)

        self._guild_mgr: GuildManager = GuildManager(self)
        self._database: Database = Database(self)

        self._img_dump: TextChannel = None  # type: ignore

################################################################################
    def __getitem__(self, guild_id: int) -> GuildData:

        return self._guild_mgr[guild_id]

################################################################################
    @property
    def db(self) -> Database:

        return self._database

################################################################################
    async def load_all(self) -> None:

        print("Loading dump channels...")
        # Image dump can be hard-coded since it's never going to be different.
        self._img_dump = await self.fetch_channel(self.IMAGE_DUMP_ID)

        load_dotenv()
        cloudinary.config(
            cloud_name=os.getenv("CLOUD_NAME"),
            api_key=os.getenv("CLOUD_API_KEY"),
            api_secret=os.getenv("CLOUD_API_SECRET"),
            secure=True
        )

        print("Dump channels loaded.")
        print("Initializing guilds data...")

        # Load Guilds and make an ID list to compare against the database.
        guild_ids = []
        for guild in self.guilds:
            self._guild_mgr.init_guild(guild)
            guild_ids.append(guild.id)

        # Load all data from the database.
        payload = self._database.load_all()

        # try:
        #     log_folder = "RuntimeLogs/"
        #     file_path = log_folder + "payload.json"
        #     os.makedirs(log_folder, exist_ok=True)
        #     with open(file_path, 'w+', encoding='utf8') as file:
        #         file.write(json.dumps(payload, indent=2))
        #         log.info(None, f'Wrote payload to {file_path}')
        # except OSError as e:
        #     log.error(None, f'Error reading or writing to {file_path}: {e.args}')

        # Load data from the database into the guilds.
        for data in payload:
            frogge = self[data["id"]]
            if frogge is None:
                continue
            await frogge.load_all(data["data"])
            guild_ids.remove(frogge.guild_id)

        # Guilds without data in the database are new and need to be added.
        if guild_ids:
            for gid in guild_ids:
                self._database.insert.guild(gid)

        print("-------------------------")
        print(f"Logged in as: {self.user.name}#{self.user.discriminator} ({self.user.id})")
        print(f"Memory Usage: {tracemalloc.get_traced_memory()[0] / 1024 ** 2:.2f} MB")
        print(f" API Latency: {self.latency * 1000:.2f} ms")
        print("-------------------------")

################################################################################
    async def dump_image(self, image: Attachment) -> str:
        """Dumps an image into the image dump channel and returns the URL.

        Parameters:
        -----------
        image : :class:`Attachment`
            The image to dump.

        Returns:
        --------
        :class:`str`
            The URL of the dumped image.
        """

        file = await image.to_file()
        post = await self._img_dump.send(file=file)   # type: ignore

        return post.attachments[0].url

################################################################################
    @staticmethod
    async def dump_image_cloudinary(image: Attachment) -> str:

        ret = cloudinary.uploader.upload(await image.read())
        return ret["secure_url"]

################################################################################
