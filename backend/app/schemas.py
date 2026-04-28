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
    stock_code: Optional[str] = None


class UserAllHoldings(BaseModel):
    stock_id: int
    stock_name: str
    stock_code: str
    shares: int
    current_price: float
    market_value: float
    percentage: Optional[float] = None


class UserHoldingsDetail(BaseModel):
    username: str
    balance: float
    holdings: List[UserAllHoldings]
    total_asset: float


class FollowTradeItem(BaseModel):
    stock_code: str
    stock_name: str
    shares: int
    price: float
    total_amount: float


class FollowTradePlan(BaseModel):
    target_username: str
    total_budget: float
    items: List[FollowTradeItem]
    total_cost: float


class FollowTradeRequest(BaseModel):
    target_username: str


class TopicCreate(BaseModel):
    title: str
    content: str
    stock_code: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    show_return_rate: bool = False


class TopicUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None


class CommentCreate(BaseModel):
    content: str
    parent_id: Optional[int] = None
    show_return_rate: bool = False


class PriceTrendPoint(BaseModel):
    price: float
    recorded_at: datetime


class StockTrendInfo(BaseModel):
    stock_name: str
    stock_code: str
    start_price: Optional[float] = None
    end_price: Optional[float] = None
    change_percent: Optional[float] = None
    price_history: List[PriceTrendPoint]


class UserTitleInfo(BaseModel):
    return_rate: float
    title: str
    title_color: str


class TopicResponse(BaseModel):
    id: int
    user_id: int
    username: str
    stock_id: Optional[int] = None
    stock_name: Optional[str] = None
    stock_code: Optional[str] = None
    title: str
    content: str
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    show_return_rate: bool
    user_return_rate: Optional[float] = None
    user_title: Optional[str] = None
    user_title_color: Optional[str] = None
    stock_trend: Optional[StockTrendInfo] = None
    comment_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CommentResponse(BaseModel):
    id: int
    user_id: int
    username: str
    topic_id: int
    parent_id: Optional[int] = None
    content: str
    show_return_rate: bool
    user_return_rate: Optional[float] = None
    user_title: Optional[str] = None
    user_title_color: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
