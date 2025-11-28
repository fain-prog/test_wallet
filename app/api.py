from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import OperationIn, BalanceOut
from app.database import get_session
from app.crud import get_wallet, change_balance

router = APIRouter(prefix="/api/v1/wallets")


@router.post("/{wallet_uuid}/operation", status_code=200)
async def operation(wallet_uuid: str, body: OperationIn, session: AsyncSession = Depends(get_session)):
    amount = body.amount
    try:
        if body.operation_type == 'DEPOSIT':
            wallet = await change_balance(session, wallet_uuid, amount, withdraw=False)
        else:
            wallet = await change_balance(session, wallet_uuid, amount, withdraw=True)
        await session.commit()
        return {"wallet_uuid": wallet.uuid, "balance": wallet.balance}
    except ValueError as e:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail='internal error')


@router.get("/{wallet_uuid}", response_model=BalanceOut)
async def get_balance(wallet_uuid: str, session: AsyncSession = Depends(get_session)):
    wallet = await get_wallet(session, wallet_uuid)
    if not wallet:
        # If not exists, return zero balance and create lazily
        wallet = await change_balance(session, wallet_uuid, 0, withdraw=False)
        await session.commit()
    return BalanceOut(wallet_uuid=wallet.uuid, balance=wallet.balance)
