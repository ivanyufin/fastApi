import asyncio
from typing import Annotated
import asyncpg
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import select
from config import settings
from uuid import UUID
from decimal import Decimal
from pydantic import BaseModel
from fastapi import Depends

async_engine = create_async_engine(url=settings.DATABASE_URL_asyncpg)

new_session = async_sessionmaker(async_engine, expire_on_commit=False)


async def get_session():
    async with new_session() as session:
        yield session

session_dep = Annotated[AsyncSession, Depends(get_session)]

class Base(DeclarativeBase):
    pass

class WalletModel(Base):
    __tablename__ = "wallets"
    wallet_uuid: Mapped[UUID] = mapped_column(primary_key=True)
    balance: Mapped[Decimal]
    deposit: Mapped[Decimal]

class WalletSchema(BaseModel):
    wallet_uuid : UUID
    balance : Decimal
    deposit : Decimal

async def setup_database():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    return { "success":"True" }

async def add_wallet_db(wallet: WalletSchema, session: session_dep):
    new_wallet = WalletModel(
        wallet_uuid=wallet.wallet_uuid,
        balance=wallet.balance,
        deposit=wallet.deposit
    )
    session.add(new_wallet)
    await session.commit()
    return { "success":"True" }

async def get_wallet_db(wallet_id: UUID, session: session_dep):
    query = select(WalletModel).where(
        WalletModel.wallet_uuid == wallet_id
    ).with_for_update()
    result = await session.execute(query)
    return result.scalar_one_or_none()
