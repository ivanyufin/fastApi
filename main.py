from contextlib import asynccontextmanager
import asyncio
from fastapi import FastAPI, HTTPException
from uuid import UUID
from enum import Enum
from decimal import Decimal
from pydantic import BaseModel
import uvicorn
from database import setup_database, add_wallet_db, new_session, WalletSchema, async_engine, get_wallet_db

class Wallet(BaseModel):# Кошелек
    wallet_uuid : UUID
    balance : Decimal
    deposit : Decimal

class OperationType(str, Enum):# Тип операции над кошельком
    DEPOSIT = 'DEPOSIT'# Перевод на депозит
    WITHDRAW = 'WITHDRAW'# Снятие денег
    ADD = 'ADD'# Пополнение баланса

async def setup():
    await setup_database()

    async with new_session() as session:
        wallet1 = WalletSchema(
            wallet_uuid=UUID('550e8400-e29b-41d4-a716-446655440000'),
            balance=Decimal("0"),
            deposit=Decimal("0")
        )
        wallet2 = WalletSchema(
            wallet_uuid=UUID('550e8400-e29b-41d4-a716-446655441234'),
            balance=Decimal("0"),
            deposit=Decimal("0")
        )
        await add_wallet_db(wallet1, session)
        await add_wallet_db(wallet2, session)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await setup()

    yield

    await async_engine.dispose()

app = FastAPI(lifespan=lifespan)

@app.get('/api/v1/wallets/{wallet_uuid}',
         tags=['Операции над балансом'],
         summary='Получить текущий баланс')
async def get_current_balance(wallet_uuid : UUID):
    async with new_session() as session:
        result = await get_wallet_db(wallet_id=wallet_uuid, session=session)
        return result
    raise HTTPException(status_code=404)

@app.post('/api/v1/wallets/{wallet_uuid}/operation/{operation_type}/{amount}',
         tags=['Операции над балансом'],
         summary='Произвести операцию над балансом')
async def operation_for_wallet(wallet_uuid : UUID, operation_type: OperationType, amount : Decimal):
    async with new_session() as session:
        wallet = await get_wallet_db(wallet_id=wallet_uuid, session=session)

        if operation_type == OperationType.ADD:
            wallet.balance += amount
            await session.commit()
            await session.refresh(wallet)
            return {"success":"True", "message":"Деньги успешно зачислены"}
        else:
            if wallet.balance >= amount:
                if operation_type == OperationType.DEPOSIT:
                    wallet.balance -= amount
                    wallet.deposit += amount
                    await session.commit()
                    await session.refresh(wallet)
                    return {"success": "True", "message": "Деньги успешно переведены на депозит"}
                elif operation_type == OperationType.WITHDRAW:
                    wallet.balance -= amount
                    await session.commit()
                    await session.refresh(wallet)
                    return {"success": "True", "message": "Деньги успешно сняты с баланса"}
            else:
                return {"success": "False", "message": "Недостаточное количество денег на балансе"}
    raise HTTPException(status_code=404)

if __name__ == '__main__':
    uvicorn.run("main:app", host="0.0.0.0", port=8000)
