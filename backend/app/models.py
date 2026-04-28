from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    balance = Column(Float, default=1000.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    holdings = relationship("UserStock", back_populates="user")
    trades = relationship("TradeRecord", back_populates="user")
    topics = relationship("Topic", back_populates="user")
    comments = relationship("Comment", back_populates="user")


class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    code = Column(String, unique=True, index=True)
    current_price = Column(Float, default=10.0)
    total_shares = Column(Integer, default=10000)
    available_shares = Column(Integer, default=10000)
    
    price_history = relationship("PriceHistory", back_populates="stock")
    trades = relationship("TradeRecord", back_populates="stock")
    user_holdings = relationship("UserStock", back_populates="stock")


class UserStock(Base):
    __tablename__ = "user_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_id = Column(Integer, ForeignKey("stocks.id"))
    shares = Column(Integer, default=0)
    
    user = relationship("User", back_populates="holdings")
    stock = relationship("Stock", back_populates="user_holdings")


class PriceHistory(Base):
    __tablename__ = "price_history"

    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"))
    price = Column(Float)
    recorded_at = Column(DateTime, default=datetime.utcnow)
    
    stock = relationship("Stock", back_populates="price_history")


class TradeRecord(Base):
    __tablename__ = "trade_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_id = Column(Integer, ForeignKey("stocks.id"))
    trade_type = Column(String)
    shares = Column(Integer)
    price = Column(Float)
    total_amount = Column(Float)
    executed_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="trades")
    stock = relationship("Stock", back_populates="trades")


class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=True)
    title = Column(String(200))
    content = Column(Text)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    show_return_rate = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="topics")
    comments = relationship("Comment", back_populates="topic")


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    topic_id = Column(Integer, ForeignKey("topics.id"))
    parent_id = Column(Integer, ForeignKey("comments.id"), nullable=True)
    content = Column(Text)
    show_return_rate = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="comments")
    topic = relationship("Topic", back_populates="comments")
