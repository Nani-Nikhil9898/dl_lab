from datetime import datetime
import uuid
from collections import Counter

from sqlalchemy import JSON, Column, DateTime, String, select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from core.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=False, future=True)
AsyncSessionLocal = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    preferences_json = Column(JSON, default=dict)


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, index=True)
    session_id = Column(String, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    recommendations_json = Column(JSON, default=list)
    feedback_json = Column(JSON, default=dict)


async def create_tables() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_profile(user_id: str) -> dict | None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            return None
        return {
            "id": user.id,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "preferences_json": user.preferences_json or {},
        }


async def upsert_interaction(user_id: str, session_id: str, recommendations: list) -> None:
    async with AsyncSessionLocal() as session:
        user = (await session.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
        if user is None:
            user = User(id=user_id, preferences_json={})
            session.add(user)
            await session.flush()

        existing = (
            await session.execute(
                select(Interaction).where(
                    Interaction.user_id == user_id,
                    Interaction.session_id == session_id,
                )
            )
        ).scalar_one_or_none()

        recs_serializable = recommendations if isinstance(recommendations, list) else []
        if existing:
            existing.timestamp = datetime.utcnow()
            existing.recommendations_json = recs_serializable
        else:
            session.add(
                Interaction(
                    user_id=user_id,
                    session_id=session_id,
                    timestamp=datetime.utcnow(),
                    recommendations_json=recs_serializable,
                    feedback_json={},
                )
            )

        prefs = dict(user.preferences_json or {})
        domain_counts = Counter(prefs.get("domain_counts", {}))
        recent_items = list(prefs.get("recent_items", []))
        for item in recs_serializable:
            domain = str(item.get("domain", "")).strip()
            title = str(item.get("title", "")).strip()
            if domain:
                domain_counts[domain] += 1
            if title:
                recent_items.append(title)

        prefs["domain_counts"] = dict(domain_counts)
        prefs["recent_items"] = recent_items[-20:]
        user.preferences_json = prefs
        await session.commit()


async def get_recent_interactions(user_id: str, limit: int = 10) -> list[dict]:
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Interaction)
            .where(Interaction.user_id == user_id)
            .order_by(Interaction.timestamp.desc())
            .limit(limit)
        )
        rows = result.scalars().all()
        payload: list[dict] = []
        for row in rows:
            payload.append(
                {
                    "id": row.id,
                    "session_id": row.session_id,
                    "timestamp": row.timestamp.isoformat() if row.timestamp else None,
                    "recommendations_json": row.recommendations_json or [],
                    "feedback_json": row.feedback_json or {},
                }
            )
        return payload


async def save_feedback(user_id: str, item_id: str, feedback_type: str) -> None:
    async with AsyncSessionLocal() as session:
        user = (await session.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
        if user is None:
            user = User(id=user_id, preferences_json={})
            session.add(user)
            await session.flush()

        latest_interaction = (
            await session.execute(
                select(Interaction)
                .where(Interaction.user_id == user_id)
                .order_by(Interaction.timestamp.desc())
                .limit(1)
            )
        ).scalar_one_or_none()

        if latest_interaction is None:
            latest_interaction = Interaction(
                user_id=user_id,
                session_id=str(uuid.uuid4()),
                timestamp=datetime.utcnow(),
                recommendations_json=[],
                feedback_json={},
            )
            session.add(latest_interaction)

        feedback = dict(latest_interaction.feedback_json or {})
        feedback[item_id] = feedback_type
        latest_interaction.feedback_json = feedback

        current_prefs = dict(user.preferences_json or {})
        if feedback_type == "like":
            liked_items = current_prefs.get("liked", [])
            if item_id not in liked_items:
                liked_items.append(item_id)
            current_prefs["liked"] = liked_items
        elif feedback_type == "dislike":
            disliked_items = current_prefs.get("disliked", [])
            if item_id not in disliked_items:
                disliked_items.append(item_id)
            current_prefs["disliked"] = disliked_items
        elif feedback_type == "save":
            saved_items = current_prefs.get("saved", [])
            if item_id not in saved_items:
                saved_items.append(item_id)
            current_prefs["saved"] = saved_items

        user.preferences_json = current_prefs
        await session.commit()
