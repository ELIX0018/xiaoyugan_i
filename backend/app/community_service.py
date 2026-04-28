from datetime import datetime
from typing import Optional, List, Dict, Tuple
from sqlalchemy.orm import Session
from .models import User, UserStock, Stock, PriceHistory, Topic, Comment
from .trading_service import get_all_stocks, get_user_all_holdings

TITLE_CONFIG = [
    {"min_rate": -float('inf'), "max_rate": -0.5, "title": "韭菜", "color": "#909399"},
    {"min_rate": -0.5, "max_rate": -0.2, "title": "亏损投资者", "color": "#f56c6c"},
    {"min_rate": -0.2, "max_rate": 0, "title": "谨慎投资者", "color": "#e6a23c"},
    {"min_rate": 0, "max_rate": 0.2, "title": "新手交易者", "color": "#409eff"},
    {"min_rate": 0.2, "max_rate": 0.5, "title": "初级投资者", "color": "#67c23a"},
    {"min_rate": 0.5, "max_rate": 1.0, "title": "资深交易者", "color": "#e6a23c"},
    {"min_rate": 1.0, "max_rate": 2.0, "title": "投资高手", "color": "#f56c6c"},
    {"min_rate": 2.0, "max_rate": float('inf'), "title": "股神", "color": "#67c23a"},
]


def calculate_user_return_rate(db: Session, user_id: int) -> float:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return 0.0
    
    holdings = get_user_all_holdings(db, user_id)
    holdings_value = sum(h["market_value"] for h in holdings)
    net_asset = user.balance + holdings_value
    
    return_rate = (net_asset / 1000.0) - 1.0
    return round(return_rate, 4)


def get_user_title(return_rate: float) -> Tuple[str, str]:
    for config in TITLE_CONFIG:
        if config["min_rate"] <= return_rate < config["max_rate"]:
            return config["title"], config["color"]
    return "新手交易者", "#409eff"


def get_user_title_info(db: Session, user_id: int) -> Dict:
    return_rate = calculate_user_return_rate(db, user_id)
    title, color = get_user_title(return_rate)
    return {
        "return_rate": return_rate,
        "title": title,
        "title_color": color
    }


def get_stock_trend(
    db: Session, 
    stock_id: int, 
    start_time: Optional[datetime] = None, 
    end_time: Optional[datetime] = None,
    max_points: int = 50
) -> Optional[Dict]:
    stock = db.query(Stock).filter(Stock.id == stock_id).first()
    if not stock:
        return None
    
    query = db.query(PriceHistory).filter(PriceHistory.stock_id == stock_id)
    
    if start_time:
        query = query.filter(PriceHistory.recorded_at >= start_time)
    if end_time:
        query = query.filter(PriceHistory.recorded_at <= end_time)
    
    history = query.order_by(PriceHistory.recorded_at).all()
    
    if not history:
        return {
            "stock_name": stock.name,
            "stock_code": stock.code,
            "start_price": None,
            "end_price": None,
            "change_percent": None,
            "price_history": []
        }
    
    if len(history) > max_points:
        step = len(history) // max_points
        sampled_history = history[::step]
        if sampled_history[-1] != history[-1]:
            sampled_history.append(history[-1])
        history = sampled_history
    
    start_price = history[0].price
    end_price = history[-1].price
    
    if start_price != 0:
        change_percent = ((end_price - start_price) / start_price) * 100
    else:
        change_percent = 0
    
    return {
        "stock_name": stock.name,
        "stock_code": stock.code,
        "start_price": start_price,
        "end_price": end_price,
        "change_percent": round(change_percent, 2),
        "price_history": [
            {"price": h.price, "recorded_at": h.recorded_at}
            for h in history
        ]
    }


def create_topic(
    db: Session,
    user_id: int,
    title: str,
    content: str,
    stock_code: Optional[str] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    show_return_rate: bool = False
) -> Topic:
    stock_id = None
    if stock_code:
        stock = db.query(Stock).filter(Stock.code == stock_code).first()
        if stock:
            stock_id = stock.id
    
    topic = Topic(
        user_id=user_id,
        stock_id=stock_id,
        title=title,
        content=content,
        start_time=start_time,
        end_time=end_time,
        show_return_rate=show_return_rate
    )
    db.add(topic)
    db.commit()
    db.refresh(topic)
    return topic


def get_topic_list(
    db: Session,
    stock_code: Optional[str] = None,
    user_id: Optional[int] = None,
    limit: int = 20,
    offset: int = 0
) -> List[Topic]:
    query = db.query(Topic)
    
    if stock_code:
        stock = db.query(Stock).filter(Stock.code == stock_code).first()
        if stock:
            query = query.filter(Topic.stock_id == stock.id)
    
    if user_id:
        query = query.filter(Topic.user_id == user_id)
    
    return query.order_by(Topic.created_at.desc()).offset(offset).limit(limit).all()


def get_topic_by_id(db: Session, topic_id: int) -> Optional[Topic]:
    return db.query(Topic).filter(Topic.id == topic_id).first()


def create_comment(
    db: Session,
    user_id: int,
    topic_id: int,
    content: str,
    parent_id: Optional[int] = None,
    show_return_rate: bool = False
) -> Comment:
    comment = Comment(
        user_id=user_id,
        topic_id=topic_id,
        parent_id=parent_id,
        content=content,
        show_return_rate=show_return_rate
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def get_topic_comments(
    db: Session,
    topic_id: int,
    limit: int = 50,
    offset: int = 0
) -> List[Comment]:
    return db.query(Comment).filter(
        Comment.topic_id == topic_id
    ).order_by(Comment.created_at.asc()).offset(offset).limit(limit).all()


def get_comment_count(db: Session, topic_id: int) -> int:
    return db.query(Comment).filter(Comment.topic_id == topic_id).count()
