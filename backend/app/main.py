import asyncio
import threading
import time
from contextlib import asynccontextmanager
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .database import engine, Base, SessionLocal
from .models import User, Stock, PriceHistory
from .routers import auth, stock, community
from .trading_service import (
    get_or_create_virtual_user, get_all_stocks,
    record_price_history, virtual_trader_execute
)

scheduler_running = False


def run_scheduler():
    global scheduler_running
    
    price_record_interval = 30
    virtual_trade_interval = 10
    
    last_price_record_time = time.time()
    last_virtual_trade_time = time.time()
    
    while scheduler_running:
        current_time = time.time()
        
        if current_time - last_price_record_time >= price_record_interval:
            try:
                db = SessionLocal()
                stocks = get_all_stocks(db)
                for stock in stocks:
                    record_price_history(db, stock.id)
                db.close()
                last_price_record_time = current_time
                print(f"[{datetime.now()}] 价格记录已更新")
            except Exception as e:
                print(f"价格记录错误: {e}")
        
        if current_time - last_virtual_trade_time >= virtual_trade_interval:
            try:
                db = SessionLocal()
                virtual_trader_execute(db)
                db.close()
                last_virtual_trade_time = current_time
                print(f"[{datetime.now()}] 虚拟用户交易已执行")
            except Exception as e:
                print(f"虚拟交易错误: {e}")
        
        time.sleep(1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global scheduler_running
    
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        get_or_create_virtual_user(db)
        stocks = get_all_stocks(db)
        
        for stock in stocks:
            history_count = db.query(PriceHistory).filter(
                PriceHistory.stock_id == stock.id
            ).count()
            
            if history_count == 0:
                initial_history = PriceHistory(
                    stock_id=stock.id,
                    price=stock.current_price,
                    recorded_at=datetime.utcnow()
                )
                db.add(initial_history)
                db.commit()
                print(f"股票 {stock.name} 初始价格历史已创建")
    finally:
        db.close()
    
    scheduler_running = True
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()
    print("定时任务已启动")
    
    yield
    
    scheduler_running = False
    print("应用已关闭")


app = FastAPI(
    title="小鱼干股票交易系统",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(stock.router)
app.include_router(community.router)


@app.get("/")
def root():
    return {"message": "小鱼干股票交易系统 API", "version": "1.0.0"}


@app.get("/api/health")
def health_check():
    return {"status": "healthy"}
