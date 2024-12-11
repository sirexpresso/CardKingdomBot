from __future__ import annotations

import os
from contextlib import contextmanager
from typing import TYPE_CHECKING, Any, Dict, List
from contextlib import contextmanager

from dotenv import load_dotenv
from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, Session, scoped_session

from .DatabaseInserter import DatabaseInserter
from .DatabaseDeleter import DatabaseDeleter
from .DatabaseUpdater import DatabaseUpdater
from .DatabaseLoader import DatabaseLoader

if TYPE_CHECKING:
    from Classes import CWTBot
################################################################################

__all__ = ("Database", )

################################################################################
class Database:

    __slots__ = (
        "_state",
        "_inserter",
        "_updater",
        "_deleter",
        "_loader",
        "_engine",
        "_session",
    )

################################################################################
    def __init__(self, state: CWTBot) -> None:

        self._state: CWTBot = state

        load_dotenv()
        self._engine: Engine = create_engine(
            os.getenv("DATABASE_URL")
            if os.getenv("DEBUG") == "True"
            else os.getenv("PRODUCTION_DATABASE_URL"),
            pool_size=5,
            max_overflow=0,
            pool_pre_ping=True,
            pool_timeout=30,
            pool_recycle=1800
        )
        self._session = scoped_session(
            sessionmaker(autocommit=False, autoflush=False, bind=self._engine)
        )

        self._inserter: DatabaseInserter = DatabaseInserter(self)
        self._updater: DatabaseUpdater = DatabaseUpdater(self)
        self._deleter: DatabaseDeleter = DatabaseDeleter(self)
        self._loader: DatabaseLoader = DatabaseLoader(self)

################################################################################
    @property
    def insert(self) -> DatabaseInserter:

        return self._inserter

################################################################################
    @property
    def update(self) -> DatabaseUpdater:

        return self._updater

################################################################################
    @property
    def delete(self) -> DatabaseDeleter:

        return self._deleter

################################################################################
    @contextmanager
    def _get_db(self) -> Session:

        db = self._session()
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

################################################################################
    def load_all(self) -> List[Dict[str, Any]]:

        return self._loader.load_all()

################################################################################
