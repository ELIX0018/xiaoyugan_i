from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User, Stock, PriceHistory, TradeRecord, UserStock
from ..schemas import (
    StockInfo, PriceHistoryPoint, OrderBook, 
    TradeRecordResponse, UserHoldings, TradeRequest, LeaderboardEntry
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
    from ..trading_service import VIRTUAL_USER_NAME
    
    trades = db.query(TradeRecord, User.username).join(
        User, TradeRecord.user_id == User.id
    ).filter(
        User.username != VIRTUAL_USER_NAME
    ).order_by(TradeRecord.executed_at.desc()).limit(limit).all()
    
    result = []
    for trade, username in trades:
        trade_response = TradeRecordResponse(
            id=trade.id,
            stock_id=trade.stock_id,
            trade_type=trade.trade_type,
            shares=trade.shares,
            price=trade.price,
            total_amount=trade.total_amount,
            executed_at=trade.executed_at,
            username=username
        )
        result.append(trade_response)
    
    return result


@router.get("/leaderboard", response_model=List[LeaderboardEntry])
def get_leaderboard(
    limit: int = 5,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from ..trading_service import VIRTUAL_USER_NAME
    
    stock = get_or_create_stock(db)
    current_price = stock.current_price
    
    users = db.query(User).filter(
        User.username != VIRTUAL_USER_NAME
    ).all()
    
    leaderboard_data = []
    for user in users:
        holdings = db.query(UserStock).filter(
            UserStock.user_id == user.id,
            UserStock.stock_id == stock.id
        ).first()
        
        holdings_shares = holdings.shares if holdings else 0
        holdings_value = holdings_shares * current_price
        net_asset = user.balance + holdings_value
        
        leaderboard_data.append({
            "username": user.username,
            "balance": user.balance,
            "holdings_value": holdings_value,
            "net_asset": net_asset
        })
    
    leaderboard_data.sort(key=lambda x: x["net_asset"], reverse=True)
    
    result = []
    for i, entry in enumerate(leaderboard_data[:limit]):
        result.append(LeaderboardEntry(
            rank=i + 1,
            username=entry["username"],
            balance=entry["balance"],
            holdings_value=entry["holdings_value"],
            net_asset=entry["net_asset"]
        ))
    
    return result
