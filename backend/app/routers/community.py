from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User, Stock
from ..schemas import (
    TopicCreate, TopicUpdate, CommentCreate,
    TopicResponse, CommentResponse,
    StockTrendInfo, PriceTrendPoint
)
from ..routers.auth import get_current_user
from ..community_service import (
    create_topic, get_topic_list, get_topic_by_id,
    create_comment, get_topic_comments, get_comment_count,
    get_user_title_info, get_stock_trend, calculate_user_return_rate,
    get_user_title
)

router = APIRouter(prefix="/api/community", tags=["讨论社区"])


def build_topic_response(db: Session, topic) -> TopicResponse:
    from ..models import Topic
    user = db.query(User).filter(User.id == topic.user_id).first()
    stock = None
    if topic.stock_id:
        stock = db.query(Stock).filter(Stock.id == topic.stock_id).first()
    
    comment_count = get_comment_count(db, topic.id)
    
    user_return_rate = None
    user_title = None
    user_title_color = None
    
    if topic.show_return_rate and user:
        title_info = get_user_title_info(db, user.id)
        user_return_rate = title_info["return_rate"]
        user_title = title_info["title"]
        user_title_color = title_info["title_color"]
    
    stock_trend = None
    if stock and topic.start_time and topic.end_time:
        trend_data = get_stock_trend(
            db, stock.id, 
            start_time=topic.start_time, end_time=topic.end_time
        )
        if trend_data:
            stock_trend = StockTrendInfo(
                stock_name=trend_data["stock_name"],
                stock_code=trend_data["stock_code"],
                start_price=trend_data["start_price"],
                end_price=trend_data["end_price"],
                change_percent=trend_data["change_percent"],
                price_history=[
                    PriceTrendPoint(price=p["price"], recorded_at=p["recorded_at"])
                    for p in trend_data["price_history"]
                ]
            )
    
    return TopicResponse(
        id=topic.id,
        user_id=topic.user_id,
        username=user.username if user else "Unknown",
        stock_id=topic.stock_id,
        stock_name=stock.name if stock else None,
        stock_code=stock.code if stock else None,
        title=topic.title,
        content=topic.content,
        start_time=topic.start_time,
        end_time=topic.end_time,
        show_return_rate=topic.show_return_rate,
        user_return_rate=user_return_rate,
        user_title=user_title,
        user_title_color=user_title_color,
        stock_trend=stock_trend,
        comment_count=comment_count,
        created_at=topic.created_at,
        updated_at=topic.updated_at
    )


def build_comment_response(db: Session, comment) -> CommentResponse:
    from ..models import Comment
    user = db.query(User).filter(User.id == comment.user_id).first()
    
    user_return_rate = None
    user_title = None
    user_title_color = None
    
    if comment.show_return_rate and user:
        title_info = get_user_title_info(db, user.id)
        user_return_rate = title_info["return_rate"]
        user_title = title_info["title"]
        user_title_color = title_info["title_color"]
    
    return CommentResponse(
        id=comment.id,
        user_id=comment.user_id,
        username=user.username if user else "Unknown",
        topic_id=comment.topic_id,
        parent_id=comment.parent_id,
        content=comment.content,
        show_return_rate=comment.show_return_rate,
        user_return_rate=user_return_rate,
        user_title=user_title,
        user_title_color=user_title_color,
        created_at=comment.created_at
    )


@router.post("/topics", response_model=TopicResponse)
def create_new_topic(
    topic_data: TopicCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    topic = create_topic(
        db=db,
        user_id=current_user.id,
        title=topic_data.title,
        content=topic_data.content,
        stock_code=topic_data.stock_code,
        start_time=topic_data.start_time,
        end_time=topic_data.end_time,
        show_return_rate=topic_data.show_return_rate
    )
    return build_topic_response(db, topic)


@router.get("/topics", response_model=List[TopicResponse])
def list_topics(
    stock_code: Optional[str] = None,
    user_id: Optional[int] = None,
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    topics = get_topic_list(
        db=db,
        stock_code=stock_code,
        user_id=user_id,
        limit=limit,
        offset=offset
    )
    return [build_topic_response(db, topic) for topic in topics]


@router.get("/topics/{topic_id}", response_model=TopicResponse)
def get_topic_detail(
    topic_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    topic = get_topic_by_id(db, topic_id)
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="主题不存在"
        )
    return build_topic_response(db, topic)


@router.post("/topics/{topic_id}/comments", response_model=CommentResponse)
def add_comment(
    topic_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    topic = get_topic_by_id(db, topic_id)
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="主题不存在"
        )
    
    comment = create_comment(
        db=db,
        user_id=current_user.id,
        topic_id=topic_id,
        content=comment_data.content,
        parent_id=comment_data.parent_id,
        show_return_rate=comment_data.show_return_rate
    )
    return build_comment_response(db, comment)


@router.get("/topics/{topic_id}/comments", response_model=List[CommentResponse])
def list_comments(
    topic_id: int,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    topic = get_topic_by_id(db, topic_id)
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="主题不存在"
        )
    
    comments = get_topic_comments(db, topic_id, limit=limit, offset=offset)
    return [build_comment_response(db, comment) for comment in comments]


@router.get("/user-title/{user_id}")
def get_user_title_info_api(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return get_user_title_info(db, user_id)


@router.get("/my-title")
def get_my_title_info(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_user_title_info(db, current_user.id)
