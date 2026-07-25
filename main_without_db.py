from fastapi import FastAPI, HTTPException
from uuid import UUID
from enum import Enum
from decimal import Decimal
from pydantic import BaseModel
import uvicorn

app = FastAPI()

class Wallet(BaseModel):# Кошелек
    wallet_uuid : UUID
    balance : Decimal
    deposit : Decimal

class OperationType(str, Enum):# Тип операции над кошельком
    DEPOSIT = 'DEPOSIT'# Перевод на депозит
    WITHDRAW = 'WITHDRAW'# Снятие денег
    ADD = 'ADD'# Пополнение баланса

wallets = [
    {
        'wallet_uuid' : UUID('550e8400-e29b-41d4-a716-446655440000'),
        'balance' : Decimal("1000"),
        'deposit' : Decimal("0")
    },
    {
        'wallet_uuid' : UUID('550e8400-e29b-41d4-a716-446655441234'),
        'balance' : Decimal("2000"),
        'deposit' : Decimal("1000")
    }
]

@app.get('/api/v1/wallets/{wallet_uuid}',
         tags=['Операции над балансом'],
         summary='Получить текущий баланс')
def get_current_balance(wallet_uuid : UUID):
    for wallet in wallets:
        if wallet['wallet_uuid'] == wallet_uuid:
            return wallet
    raise HTTPException(status_code=404)

@app.post('/api/v1/wallets/{wallet_uuid}/operation/{operation_type}/{amount}',
         tags=['Операции над балансом'],
         summary='Произвести операцию над балансом')
def operation_for_wallet(wallet_uuid : UUID, operation_type: OperationType, amount : Decimal):
    for wallet in wallets:
        if wallet['wallet_uuid'] == wallet_uuid:
            if operation_type == OperationType.ADD:
                wallet['balance'] += amount
            else:
                if wallet['balance'] >= amount:
                    if operation_type == OperationType.DEPOSIT:
                        wallet['balance'] -= amount
                        wallet['deposit'] += amount
                        return {"success" : "True", "message" : "Деньги успешно переведены на депозит"}
                    elif operation_type == OperationType.WITHDRAW:
                        wallet['balance'] -= amount
                        return {"success" : "True", "message" : "Деньги успешно сняты с баланса"}
                else:
                    return {"success" : "False", "message" : "Недостаточное количество денег на балансе"}
    raise HTTPException(status_code=404)


if __name__ == '__main__':
    uvicorn.run("main:app", reload=True)
