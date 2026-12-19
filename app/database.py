import os
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends
from sqlalchemy import URL, event
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

ROOT = Path(__file__).resolve().parents[1]


def database_url() -> URL:
    path = os.getenv("BOTTY_DB", str(ROOT / "botty.db"))
    return URL.create("sqlite+aiosqlite", database=path)


def make_engine() -> AsyncEngine:
    engine = create_async_engine(database_url())

    @event.listens_for(engine.sync_engine, "connect")
    def enable_foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    return engine


engine = make_engine()
SessionFactory = async_sessionmaker(engine, expire_on_commit=False)


async def get_db() -> AsyncIterator[AsyncSession]:
    async with SessionFactory() as db:
        yield db


DB = Annotated[AsyncSession, Depends(get_db)]
