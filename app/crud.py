from sqlalchemy import select, update
from sqlalchemy.exc import NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.dialects.postgresql import insert

from app.models import Wallet


async def get_wallet(session: AsyncSession, wallet_uuid: str) -> Wallet | None:
    q = select(Wallet).where(Wallet.uuid == wallet_uuid)
    r = await session.execute(q)
    return r.scalar_one_or_none()


async def create_wallet_if_not_exists(session: AsyncSession, wallet_uuid: str) -> Wallet:
    # try to get
    wallet = await get_wallet(session, wallet_uuid)
    if wallet:
        return wallet
    # create
    new = Wallet(uuid=wallet_uuid, balance=0)
    session.add(new)
    await session.flush()
    return new


async def change_balance(session: AsyncSession, wallet_uuid: str, amount: int, *, withdraw: bool = False) -> Wallet:
    """
    amount: integer cents (>0)
    withdraw: if True, subtract amount

    Uses SELECT FOR UPDATE row-level lock to safely change balance concurrently.
    """
    # ensure wallet exists
    wallet = await create_wallet_if_not_exists(session, wallet_uuid)

    # Lock the row
    q = select(Wallet).where(Wallet.id == wallet.id).with_for_update()
    res = await session.execute(q)
    locked = res.scalar_one()

    if withdraw:
        if locked.balance < amount:
            raise ValueError('Insufficient funds')
        locked.balance -= amount
    else:
        locked.balance += amount

    await session.flush()
    return locked
