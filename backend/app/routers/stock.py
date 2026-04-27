from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User, Stock, PriceHistory, TradeRecord, UserStock
from ..schemas import (
    StockInfo, PriceHistoryPoint, OrderBook, 
    TradeRecordResponse, UserHoldings, TradeRequest
)
from ..routers.auth import get_current_user
from ..trading_service import (
    get_or_create_stock, get_user_holdings, generate_order_book,
    buy_stock, sell_stock
)

router = APIRouter(prefix="/api/stock", tags=["股票交易"])


@router.get("/info", response_model=StockInfo)
def get_stock_info(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = get_or_create_stock(db)
    return StockInfo(
        id=stock.id,
        name=stock.name,
        code=stock.code,
        current_price=stock.current_price,
        total_shares=stock.total_shares,
        available_shares=stock.available_shares
    )


@router.get("/history", response_model=List[PriceHistoryPoint])
def get_price_history(
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = get_or_create_stock(db)
    history = db.query(PriceHistory).filter(
        PriceHistory.stock_id == stock.id
    ).order_by(PriceHistory.recorded_at.desc()).limit(limit).all()
    
    history.reverse()
    return [
        PriceHistoryPoint(price=h.price, recorded_at=h.recorded_at)
        for h in history
    ]


@router.get("/order-book", response_model=OrderBook)
def get_order_book(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = get_or_create_stock(db)
    order_book = generate_order_book(db, stock.current_price, stock.id)
    return OrderBook(**order_book)


@router.post("/buy")
def buy(
    trade_request: TradeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = get_or_create_stock(db)
    success, message = buy_stock(
        db, current_user.id, stock.id, trade_request.shares
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return {"success": True, "message": message}


@router.post("/sell")
def sell(
    trade_request: TradeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = get_or_create_stock(db)
    success, message = sell_stock(
        db, current_user.id, stock.id, trade_request.shares
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return {"success": True, "message": message}


@router.get("/holdings", response_model=UserHoldings)
def get_user_holdings_info(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = get_or_create_stock(db)
    shares = get_user_holdings(db, current_user.id, stock.id)
    market_value = shares * stock.current_price
    
    return UserHoldings(
        stock_id=stock.id,
        stock_name=stock.name,
        stock_code=stock.code,
        shares=shares,
        current_price=stock.current_price,
        market_value=market_value
    )


@router.get("/trades", response_model=List[TradeRecordResponse])
def get_user_trades(
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    trades = db.query(TradeRecord).filter(
        TradeRecord.user_id == current_user.id
    ).order_by(TradeRecord.executed_at.desc()).limit(limit).all()
    
    return trades
