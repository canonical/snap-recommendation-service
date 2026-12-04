from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    Boolean,
    Integer,
    Float,
    String,
    DateTime,
    ForeignKey,
    JSON,
    Enum,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column
import enum

from snaprecommend import db

ALL_MEDIA_TYPES: List[str] = ["icon", "screenshot", "video", "banner", "logo"]


class Snap(db.Model):
    __tablename__: str = "snap"

    snap_id: Mapped[str] = mapped_column(String, primary_key=True)
    title: Mapped[str] = mapped_column(String)
    name: Mapped[str] = mapped_column(String)
    version: Mapped[str] = mapped_column(String)
    summary: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(String)
    icon: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    website: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    contact: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    publisher: Mapped[str] = mapped_column(String)
    revision: Mapped[int] = mapped_column(Integer)
    links: Mapped[JSON] = mapped_column(JSON)
    media: Mapped[JSON] = mapped_column(JSON)
    developer_validation: Mapped[str] = mapped_column(String)
    license: Mapped[str] = mapped_column(String)
    last_updated: Mapped[datetime] = mapped_column(DateTime)
    active_devices: Mapped[int] = mapped_column(Integer, default=0)
    raw_rating: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    total_votes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    reaches_min_threshold: Mapped[bool] = mapped_column(Boolean, default=False)
    excluded: Mapped[bool] = mapped_column(Boolean, default=False)
    date_published: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    categories: Mapped[Optional[JSON]] = mapped_column(JSON, nullable=True)
    origin: Mapped[Optional[str]] = mapped_column(String, nullable=True)


class RecommendationCategory(db.Model):
    """
    This table is used to store recommendation categories.
    """

    id: Mapped[str] = mapped_column(
        String, primary_key=True
    )  # This is the slug, e.g. 'popularity', 'recent', 'trending'
    name: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(String)


class SnapRecommendationScore(db.Model):
    """
    This table is used to store the current scores for each snap.
    """

    snap_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("snap.snap_id", ondelete="CASCADE"),
        primary_key=True,
    )
    category: Mapped[str] = mapped_column(
        String,
        ForeignKey("recommendation_category.id", ondelete="CASCADE"),
        primary_key=True,
    )
    score: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now
    )


class SnapRecommendationScoreHistory(db.Model):
    """
    This table is used to store the historical data for scores for each snap.
    """

    snap_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("snap.snap_id", ondelete="CASCADE"),
        primary_key=True,
    )
    category: Mapped[str] = mapped_column(
        String,
        ForeignKey("recommendation_category.id", ondelete="CASCADE"),
        primary_key=True,
    )
    score: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, primary_key=True
    )


class FeaturedHistory(db.Model):
    """
    One row each time a snap is added to the featured list.
    """

    __tablename__: str = "featured_history"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    snap_id: Mapped[str] = mapped_column(String, nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    name: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    publisher: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    icon: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    featured_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    is_manual: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    selection_reason: Mapped[Optional[JSON]] = mapped_column(
        JSON, nullable=True
    )
    is_snapshot: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )

    __table_args__ = (
        Index("ix_featured_history_snap_id_featured_at", "snap_id", "featured_at"),
    )


class SnapCollection(db.Model):
    """
    This table is used to store snap collections.
    Snap collections are hand-picked collections of snaps.
    """

    __tablename__ = "snap_collection"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(String)


class SnapCollectionSnap(db.Model):
    """
    This table is used to store the snaps that are part of each snap collection.
    """

    __tablename__ = "snap_collection_snap"

    snap_collection_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("snap_collection.id", ondelete="CASCADE"),
        primary_key=True,
    )
    snap_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("snap.snap_id", ondelete="CASCADE"),
        primary_key=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now
    )


class Settings(db.Model):
    """
    This table is used to store site wide settings + metadata for the application.
    """

    key: Mapped[str] = mapped_column(String, primary_key=True)
    value: Mapped[JSON] = mapped_column(JSON)


class PipelineSteps(enum.Enum):
    COLLECT = "collect"
    FILTER = "filter"
    EXTRA_FIELDS = "extra_fields"
    SCORE = "score"
    FEATURED = "featured"


class PipelineStepLog(db.Model):
    """
    This table is used to store the status of each step in the pipeline.
    """

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    step: Mapped[PipelineSteps] = mapped_column(
        Enum(PipelineSteps, native_enum=False)
    )
    success: Mapped[bool] = mapped_column(Boolean)
    message: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now
    )
