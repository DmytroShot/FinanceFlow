from pydantic import BaseModel, Field

class WalletCreate(BaseModel):
    name: str = Field(..., max_length=100, examples=["Гривнева ФОП"])
    currency: str = Field("USD", max_length=3, examples=["USD", "UAH"])

class WalletResponse(BaseModel):
    id: int
    user_id: int
    name: str
    balance: float
    currency: str

    class Config:
        from_attributes = True

class TransferRequest(BaseModel):
    from_wallet_id: int
    to_wallet_id: int
    amount: float = Field(..., gt=0, description="Сума переказу повинна бути більшою за 0")

    

class DepositRequest(BaseModel):
    wallet_id: int
    amount: float # або Decimal, залежно від того, що у тебе в базі