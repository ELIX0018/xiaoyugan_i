import random
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from sqlalchemy.orm import Session
from .models import User, Stock, UserStock, PriceHistory, TradeRecord

STOCK_INIT_PRICE = 10.0
STOCK_INIT_SHARES = 10000
VIRTUAL_USER_NAME = "virtual_trader"
VIRTUAL_USER_PASSWORD = "virtual_password_123"
PRICE_FACTOR = 10.0

ORDER_BOOK_SPREAD = 0.005

STOCKS_CONFIG = [
    {"name": "小鱼干概念股", "code": "XIAOYUGAN"},
    {"name": "小笼包概念股", "code": "XIAOLONGBAO"},
    {"name": "番茄炒蛋概念股", "code": "FANQIECHAODAN"}
]

TRADE_ACTIVITY = {}


def get_or_init_stock_activity(stock_code: str) -> Dict:
    global TRADE_ACTIVITY
    if stock_code not in TRADE_ACTIVITY:
        TRADE_ACTIVITY[stock_code] = {
            "buy_volume": 0,
            "sell_volume": 0,
            "last_update": None
        }
    return TRADE_ACTIVITY[stock_code]


def reset_trade_activity():
    global TRADE_ACTIVITY
    TRADE_ACTIVITY = {}


def add_trade_activity(stock_code: str, is_buy: bool, shares: int):
    global TRADE_ACTIVITY
    activity = get_or_init_stock_activity(stock_code)
    if is_buy:
        activity["buy_volume"] += shares
    else:
        activity["sell_volume"] += shares
    activity["last_update"] = datetime.utcnow()


def get_or_create_virtual_user(db: Session) -> User:
    user = db.query(User).filter(User.username == VIRTUAL_USER_NAME).first()
    if not user:
        from .security import get_password_hash
        user = User(
            username=VIRTUAL_USER_NAME,
            hashed_password=get_password_hash(VIRTUAL_USER_PASSWORD),
            balance=float('inf')
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def get_or_create_stock(db: Session, stock_code: str = None) -> Stock:
    if stock_code is None:
        stock_code = "XIAOYUGAN"
    
    stock = db.query(Stock).filter(Stock.code == stock_code).first()
    if not stock:
        stock_config = next((s for s in STOCKS_CONFIG if s["code"] == stock_code), None)
        if stock_config:
            stock = Stock(
                name=stock_config["name"],
                code=stock_config["code"],
                current_price=STOCK_INIT_PRICE,
                total_shares=STOCK_INIT_SHARES,
                available_shares=STOCK_INIT_SHARES
            )
        else:
            stock = Stock(
                name="小鱼干概念股",
                code="XIAOYUGAN",
                current_price=STOCK_INIT_PRICE,
                total_shares=STOCK_INIT_SHARES,
                available_shares=STOCK_INIT_SHARES
            )
        db.add(stock)
        db.commit()
        db.refresh(stock)
    return stock


def get_all_stocks(db: Session) -> List[Stock]:
    for stock_config in STOCKS_CONFIG:
        get_or_create_stock(db, stock_config["code"])
    
    return db.query(Stock).order_by(Stock.id).all()


def get_user_holdings(db: Session, user_id: int, stock_id: int) -> int:
    holding = db.query(UserStock).filter(
        UserStock.user_id == user_id,
        UserStock.stock_id == stock_id
    ).first()
    return holding.shares if holding else 0


def update_user_holdings(db: Session, user_id: int, stock_id: int, shares: int):
    holding = db.query(UserStock).filter(
        UserStock.user_id == user_id,
        UserStock.stock_id == stock_id
    ).first()
    if holding:
        holding.shares += shares
        if holding.shares < 0:
            holding.shares = 0
    else:
        holding = UserStock(
            user_id=user_id,
            stock_id=stock_id,
            shares=max(shares, 0)
        )
        db.add(holding)
    db.commit()


def calculate_new_price(current_price: float, shares: int, is_buy: bool) -> float:
    total_shares = STOCK_INIT_SHARES
    price_factor = shares / total_shares * PRICE_FACTOR
    if is_buy:
        new_price = current_price * (1 + price_factor)
    else:
        new_price = current_price * (1 - price_factor)
    return round(new_price, 2)


def get_recent_trades_stats(db: Session, stock_id: int, limit: int = 20) -> Dict:
    from .models import TradeRecord
    trades = db.query(TradeRecord).filter(
        TradeRecord.stock_id == stock_id
    ).order_by(TradeRecord.executed_at.desc()).limit(limit).all()
    
    buy_volume = sum(t.shares for t in trades if t.trade_type == 'buy')
    sell_volume = sum(t.shares for t in trades if t.trade_type == 'sell')
    total_trades = len(trades)
    
    return {
        "buy_volume": buy_volume,
        "sell_volume": sell_volume,
        "total_trades": total_trades
    }


def generate_order_book(db: Session, current_price: float, stock_code: str = None, stock_id: int = None) -> Dict:
    orders = {
        "bids": [],
        "asks": []
    }
    
    if stock_code:
        activity = get_or_init_stock_activity(stock_code)
        activity_buy = activity["buy_volume"]
        activity_sell = activity["sell_volume"]
    else:
        activity_buy = 0
        activity_sell = 0
    
    db_buy = 0
    db_sell = 0
    
    if stock_id:
        stats = get_recent_trades_stats(db, stock_id, limit=10)
        db_buy = stats["buy_volume"]
        db_sell = stats["sell_volume"]
    
    total_buy = activity_buy + db_buy
    total_sell = activity_sell + db_sell
    
    base_buy = max(100, total_buy) if total_buy > 0 else 150
    base_sell = max(100, total_sell) if total_sell > 0 else 150
    
    bid_spread = current_price * ORDER_BOOK_SPREAD
    ask_spread = current_price * ORDER_BOOK_SPREAD
    
    for i in range(1, 4):
        bid_price = round(current_price - (i * bid_spread), 2)
        bid_shares = base_buy // i + random.randint(30, 80)
        orders["bids"].append({
            "price": bid_price,
            "shares": bid_shares
        })
        
        ask_price = round(current_price + (i * ask_spread), 2)
        ask_shares = base_sell // i + random.randint(30, 80)
        orders["asks"].append({
            "price": ask_price,
            "shares": ask_shares
        })
    
    return orders


def buy_stock(db: Session, user_id: int, stock_id: int, shares: int) -> Tuple[bool, str]:
    if shares <= 0:
        return False, "购买数量必须大于0"
    
    stock = db.query(Stock).filter(Stock.id == stock_id).first()
    if not stock:
        return False, "股票不存在"
    
    current_price = stock.current_price
    total_cost = current_price * shares
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return False, "用户不存在"
    
    if user.username != VIRTUAL_USER_NAME and user.balance < total_cost:
        return False, "余额不足"
    
    if stock.available_shares < shares:
        return False, "流通股不足"
    
    if user.username != VIRTUAL_USER_NAME:
        user.balance -= total_cost
    stock.available_shares -= shares
    
    new_price = calculate_new_price(current_price, shares, is_buy=True)
    stock.current_price = new_price
    
    update_user_holdings(db, user_id, stock_id, shares)
    
    add_trade_activity(stock.code, is_buy=True, shares=shares)
    
    trade = TradeRecord(
        user_id=user_id,
        stock_id=stock_id,
        trade_type="buy",
        shares=shares,
        price=current_price,
        total_amount=total_cost
    )
    db.add(trade)
    db.commit()
    
    return True, f"买入成功！价格从 {current_price} 上涨到 {new_price}"


def sell_stock(db: Session, user_id: int, stock_id: int, shares: int) -> Tuple[bool, str]:
    if shares <= 0:
        return False, "卖出数量必须大于0"
    
    stock = db.query(Stock).filter(Stock.id == stock_id).first()
    if not stock:
        return False, "股票不存在"
    
    current_price = stock.current_price
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return False, "用户不存在"
    
    user_holdings = get_user_holdings(db, user_id, stock_id)
    if user_holdings < shares:
        return False, f"持股不足，当前持股: {user_holdings}股"
    
    total_revenue = current_price * shares
    
    if user.username != VIRTUAL_USER_NAME:
        user.balance += total_revenue
    stock.available_shares += shares
    
    new_price = calculate_new_price(current_price, shares, is_buy=False)
    stock.current_price = new_price
    
    update_user_holdings(db, user_id, stock_id, -shares)
    
    add_trade_activity(stock.code, is_buy=False, shares=shares)
    
    trade = TradeRecord(
        user_id=user_id,
        stock_id=stock_id,
        trade_type="sell",
        shares=shares,
        price=current_price,
        total_amount=total_revenue
    )
    db.add(trade)
    db.commit()
    
    return True, f"卖出成功！价格从 {current_price} 下跌到 {new_price}"


def record_price_history(db: Session, stock_id: int):
    stock = db.query(Stock).filter(Stock.id == stock_id).first()
    if stock:
        history = PriceHistory(
            stock_id=stock_id,
            price=stock.current_price,
            recorded_at=datetime.utcnow()
        )
        db.add(history)
        db.commit()


def virtual_trader_execute(db: Session):
    virtual_user = get_or_create_virtual_user(db)
    all_stocks = get_all_stocks(db)
    
    stock = random.choice(all_stocks)
    
    is_buy = random.choice([True, False])
    shares = random.randint(10, 50)
    
    if not is_buy:
        user_holdings = get_user_holdings(db, virtual_user.id, stock.id)
        if user_holdings < shares:
            if user_holdings > 0:
                shares = user_holdings
            else:
                is_buy = True
    
    if is_buy:
        buy_stock(db, virtual_user.id, stock.id, shares)
    else:
        sell_stock(db, virtual_user.id, stock.id, shares)


def get_user_all_holdings(db: Session, user_id: int) -> List[Dict]:
    holdings = db.query(UserStock, Stock).join(
        Stock, UserStock.stock_id == Stock.id
    ).filter(
        UserStock.user_id == user_id,
        UserStock.shares > 0
    ).all()
    
    result = []
    for holding, stock in holdings:
        market_value = holding.shares * stock.current_price
        result.append({
            "stock_id": stock.id,
            "stock_name": stock.name,
            "stock_code": stock.code,
            "shares": holding.shares,
            "current_price": stock.current_price,
            "market_value": market_value
        })
    
    return result
