from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User, Stock, PriceHistory, TradeRecord, UserStock
from ..schemas import (
    StockInfo, PriceHistoryPoint, OrderBook, 
    TradeRecordResponse, UserHoldings, TradeRequest, LeaderboardEntry,
    UserAllHoldings, UserHoldingsDetail, FollowTradePlan, FollowTradeRequest
)
from ..routers.auth import get_current_user
from ..trading_service import (
    get_or_create_stock, get_all_stocks, get_user_holdings, get_user_all_holdings,
    generate_order_book, buy_stock, sell_stock, VIRTUAL_USER_NAME
)

router = APIRouter(prefix="/api/stock", tags=["股票交易"])


@router.get("/list", response_model=List[StockInfo])
def get_stock_list(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stocks = get_all_stocks(db)
    return [
        StockInfo(
            id=stock.id,
            name=stock.name,
            code=stock.code,
            current_price=stock.current_price,
            total_shares=stock.total_shares,
            available_shares=stock.available_shares
        )
        for stock in stocks
    ]


@router.get("/info", response_model=StockInfo)
def get_stock_info(
    stock_code: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = get_or_create_stock(db, stock_code)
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
    stock_code: str = None,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = get_or_create_stock(db, stock_code)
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
    stock_code: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = get_or_create_stock(db, stock_code)
    order_book = generate_order_book(db, stock.current_price, stock.code, stock.id)
    return OrderBook(**order_book)


@router.post("/buy")
def buy(
    trade_request: TradeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = get_or_create_stock(db, trade_request.stock_code)
    success, message = buy_stock(
        db, current_user.id, stock.id, trade_request.shares
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return {"success": True, "message": message, "stock_code": stock.code}


@router.post("/sell")
def sell(
    trade_request: TradeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = get_or_create_stock(db, trade_request.stock_code)
    success, message = sell_stock(
        db, current_user.id, stock.id, trade_request.shares
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return {"success": True, "message": message, "stock_code": stock.code}


@router.get("/holdings", response_model=UserHoldings)
def get_user_holdings_info(
    stock_code: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = get_or_create_stock(db, stock_code)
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


@router.get("/all-holdings", response_model=List[UserAllHoldings])
def get_user_all_holdings_info(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    holdings = get_user_all_holdings(db, current_user.id)
    
    total_holdings_value = sum(h["market_value"] for h in holdings)
    total_asset = current_user.balance + total_holdings_value
    
    result = []
    for holding in holdings:
        percentage = (holding["market_value"] / total_asset * 100) if total_asset > 0 else 0
        result.append(UserAllHoldings(
            stock_id=holding["stock_id"],
            stock_name=holding["stock_name"],
            stock_code=holding["stock_code"],
            shares=holding["shares"],
            current_price=holding["current_price"],
            market_value=holding["market_value"],
            percentage=round(percentage, 2)
        ))
    
    return result


@router.get("/trades", response_model=List[TradeRecordResponse])
def get_user_trades(
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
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
    all_stocks = get_all_stocks(db)
    stock_prices = {stock.id: stock.current_price for stock in all_stocks}
    
    users = db.query(User).filter(
        User.username != VIRTUAL_USER_NAME
    ).all()
    
    leaderboard_data = []
    for user in users:
        holdings = db.query(UserStock).filter(
            UserStock.user_id == user.id
        ).all()
        
        holdings_value = sum(
            h.shares * stock_prices.get(h.stock_id, 0) 
            for h in holdings
        )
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


@router.get("/user-holdings/{username}", response_model=UserHoldingsDetail)
def get_user_holdings_by_username(
    username: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    holdings = get_user_all_holdings(db, user.id)
    
    total_holdings_value = sum(h["market_value"] for h in holdings)
    total_asset = user.balance + total_holdings_value
    
    holdings_with_percentage = []
    for holding in holdings:
        percentage = (holding["market_value"] / total_asset * 100) if total_asset > 0 else 0
        holdings_with_percentage.append(UserAllHoldings(
            stock_id=holding["stock_id"],
            stock_name=holding["stock_name"],
            stock_code=holding["stock_code"],
            shares=holding["shares"],
            current_price=holding["current_price"],
            market_value=holding["market_value"],
            percentage=round(percentage, 2)
        ))
    
    return UserHoldingsDetail(
        username=user.username,
        balance=user.balance,
        holdings=holdings_with_percentage,
        total_asset=total_asset
    )


@router.post("/follow-trade-plan", response_model=FollowTradePlan)
def generate_follow_trade_plan(
    request: FollowTradeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    target_user = db.query(User).filter(User.username == request.target_username).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="目标用户不存在"
        )
    
    target_holdings = get_user_all_holdings(db, target_user.id)
    
    if not target_holdings:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="目标用户没有持仓"
        )
    
    total_target_value = sum(h["market_value"] for h in target_holdings)
    total_target_asset = target_user.balance + total_target_value
    
    budget = current_user.balance
    
    items = []
    total_cost = 0
    
    for holding in target_holdings:
        if total_target_asset == 0:
            continue
        
        target_percentage = holding["market_value"] / total_target_asset
        allocated_budget = budget * target_percentage
        
        if allocated_budget < holding["current_price"]:
            continue
        
        shares = int(allocated_budget / holding["current_price"])
        if shares <= 0:
            continue
        
        cost = shares * holding["current_price"]
        total_cost += cost
        
        items.append({
            "stock_code": holding["stock_code"],
            "stock_name": holding["stock_name"],
            "shares": shares,
            "price": holding["current_price"],
            "total_amount": cost
        })
    
    if not items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="余额不足，无法生成跟投计划"
        )
    
    return FollowTradePlan(
        target_username=request.target_username,
        total_budget=budget,
        items=[FollowTradeItem(**item) for item in items],
        total_cost=round(total_cost, 2)
    )


@router.post("/execute-follow-trade")
def execute_follow_trade(
    request: FollowTradeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    target_user = db.query(User).filter(User.username == request.target_username).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="目标用户不存在"
        )
    
    target_holdings = get_user_all_holdings(db, target_user.id)
    
    if not target_holdings:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="目标用户没有持仓"
        )
    
    total_target_value = sum(h["market_value"] for h in target_holdings)
    total_target_asset = target_user.balance + total_target_value
    
    remaining_budget = current_user.balance
    executed_trades = []
    failed_trades = []
    
    for holding in target_holdings:
        if total_target_asset == 0:
            continue
        
        target_percentage = holding["market_value"] / total_target_asset
        allocated_budget = remaining_budget * target_percentage
        
        stock = db.query(Stock).filter(Stock.code == holding["stock_code"]).first()
        if not stock:
            failed_trades.append({
                "stock_code": holding["stock_code"],
                "reason": "股票不存在"
            })
            continue
        
        current_price = stock.current_price
        
        if allocated_budget < current_price:
            continue
        
        shares = int(allocated_budget / current_price)
        if shares <= 0:
            continue
        
        success, message = buy_stock(db, current_user.id, stock.id, shares)
        
        if success:
            executed_trades.append({
                "stock_code": holding["stock_code"],
                "stock_name": holding["stock_name"],
                "shares": shares,
                "price": current_price,
                "total_amount": shares * current_price
            })
            remaining_budget -= shares * current_price
        else:
            failed_trades.append({
                "stock_code": holding["stock_code"],
                "reason": message
            })
    
    if not executed_trades:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="跟投失败，没有成功执行任何交易"
        )
    
    db.refresh(current_user)
    
    return {
        "success": True,
        "message": f"成功执行 {len(executed_trades)} 笔跟投交易",
        "executed_trades": executed_trades,
        "failed_trades": failed_trades,
        "remaining_balance": current_user.balance
    }
