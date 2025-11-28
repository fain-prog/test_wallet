from pydantic import BaseModel, conint
from typing import Literal


class OperationIn(BaseModel):
    operation_type: Literal['DEPOSIT', 'WITHDRAW']
    amount: conint(gt=0)


class BalanceOut(BaseModel):
    wallet_uuid: str
    balance: int  # in cents
