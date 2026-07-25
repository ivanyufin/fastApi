import pytest
from httpx import AsyncClient, ASGITransport
from main import app, UUID, OperationType, Decimal

pytestmark = pytest.mark.asyncio(loop_scope="session")

async def test_get_current_balance():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test'
    ) as asyncclient:
        wallet_uuid = UUID(
            "550e8400-e29b-41d4-a716-446655440000"
        )
        response = await asyncclient.get(f'/api/v1/wallets/{wallet_uuid}')

        assert response.status_code == 200
        data = response.json()
        if data is None:
            print("База создана, но приложение еще не было запущено")
        else:
            assert data['wallet_uuid'] == str(wallet_uuid)

async def test_operation_for_wallet_add():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test'
    ) as asyncclient:
        wallet_uuid = UUID(
            "550e8400-e29b-41d4-a716-446655440000"
        )
        operation_type = OperationType.ADD
        amount = Decimal('1000')
        response = await asyncclient.post(f'/api/v1/wallets/{wallet_uuid}/operation/{operation_type.value}/{amount}')
        assert response.status_code == 200
        data = response.json()
        assert data == {"success":"True", "message":"Деньги успешно зачислены"}

async def test_operation_for_wallet_deposit():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test'
    ) as asyncclient:
        wallet_uuid = UUID(
            "550e8400-e29b-41d4-a716-446655440000"
        )
        operation_type = OperationType.DEPOSIT
        amount = Decimal('1000')
        response = await asyncclient.post(f'/api/v1/wallets/{wallet_uuid}/operation/{operation_type.value}/{amount}')
        assert response.status_code == 200
        data = response.json()
        assert data == {"success": "True", "message": "Деньги успешно переведены на депозит"} or {"success": "False", "message": "Недостаточное количество денег на балансе"}


async def test_operation_for_wallet_withdraw():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test'
    ) as asyncclient:
        wallet_uuid = UUID(
            "550e8400-e29b-41d4-a716-446655440000"
        )
        operation_type = OperationType.WITHDRAW
        amount = Decimal('1000')
        response = await asyncclient.post(f'/api/v1/wallets/{wallet_uuid}/operation/{operation_type.value}/{amount}')
        assert response.status_code == 200
        data = response.json()
        assert data == {"success": "True", "message": "Деньги успешно сняты с баланса"} or {"success": "False", "message": "Недостаточное количество денег на балансе"}