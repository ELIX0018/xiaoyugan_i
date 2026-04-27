from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class UserBase(BaseModel):
    username: str


class UserCreate(UserBase):
    password: str


class UserLogin(UserBase):
    password: str


class UserResponse(UserBase):
    id: int
    balance: float
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class StockInfo(BaseModel):
    id: int
    name: str
    code: str
    current_price: float
    total_shares: int
    available_shares: int


class PriceHistoryPoint(BaseModel):
    price: float
    recorded_at: datetime


class OrderBookEntry(BaseModel):
    price: float
    shares: int


class OrderBook(BaseModel):
    bids: List[OrderBookEntry]
    asks: List[OrderBookEntry]


class TradeRecordBase(BaseModel):
    stock_id: int
    trade_type: str
    shares: int
    price: float
    total_amount: float
    executed_at: datetime


class TradeRecordResponse(TradeRecordBase):
    id: int
    username: Optional[str] = None

    class Config:
        from_attributes = True


class UserHoldings(BaseModel):
    stock_id: int
    stock_name: str
    stock_code: str
    shares: int
    current_price: float
    market_value: float


class LeaderboardEntry(BaseModel):
    rank: int
    username: str
    balance: float
    holdings_value: float
    net_asset: float


class TradeRequest(BaseModel):
    shares: int
