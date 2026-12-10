from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Identity,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, validates


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class User(TimestampMixin, Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("role IN ('student', 'admin')", name="ck_users_role"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(254), nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, server_default="student")

    reports: Mapped[list["Report"]] = relationship(back_populates="user", passive_deletes="all")
    history_entries: Mapped[list["ReportHistory"]] = relationship(
        back_populates="changed_by_user", passive_deletes="all"
    )
    detection_logs: Mapped[list["DetectionLog"]] = relationship(
        back_populates="user", passive_deletes="all"
    )

    @validates("email")
    def normalize_email(self, key: str, value: str) -> str:
        return value.strip().lower()


Index("uq_users_email_normalized", func.lower(func.btrim(User.email)), unique=True)


class Location(TimestampMixin, Base):
    __tablename__ = "locations"
    __table_args__ = (
        UniqueConstraint("building", "room", name="uq_locations_building_room"),
        CheckConstraint("building = btrim(building)", name="ck_locations_building_trimmed"),
        CheckConstraint("room = btrim(room)", name="ck_locations_room_trimmed"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    building: Mapped[str] = mapped_column(String(150), nullable=False)
    room: Mapped[str] = mapped_column(String(100), nullable=False)
    reports: Mapped[list["Report"]] = relationship(back_populates="location", passive_deletes="all")

    @validates("building", "room")
    def trim_location(self, key: str, value: str) -> str:
        return value.strip()


class Report(TimestampMixin, Base):
    __tablename__ = "reports"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'in_progress', 'resolved')", name="ck_reports_status"
        ),
        CheckConstraint(
            "category IN ('appliance', 'electrical', 'plumbing', 'furniture', 'facility', "
            "'connectivity', 'sanitation', 'others', 'uncategorized')",
            name="ck_reports_category",
        ),
        Index("ix_reports_location_status", "location_id", "status"),
        Index("ix_reports_location_category", "location_id", "category"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    location_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("locations.id", ondelete="RESTRICT"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(20), nullable=False, default="uncategorized")
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="pending")
    user: Mapped[User] = relationship(back_populates="reports")
    location: Mapped[Location] = relationship(back_populates="reports")
    history: Mapped[list["ReportHistory"]] = relationship(
        back_populates="report", passive_deletes="all"
    )
    detection_logs: Mapped[list["DetectionLog"]] = relationship(
        back_populates="report", passive_deletes=True
    )


Index("ix_reports_user_id", Report.user_id)
Index("ix_reports_created_at", Report.created_at)


class ReportHistory(Base):
    __tablename__ = "report_history"
    __table_args__ = (
        CheckConstraint(
            "previous_status IS NULL OR previous_status IN ('pending', 'in_progress', 'resolved')",
            name="ck_report_history_previous_status",
        ),
        CheckConstraint(
            "status IN ('pending', 'in_progress', 'resolved')", name="ck_report_history_status"
        ),
        Index("ix_report_history_report_timestamp", "report_id", "timestamp"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    report_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )
    changed_by: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    previous_status: Mapped[str | None] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    report: Mapped[Report] = relationship(back_populates="history")
    changed_by_user: Mapped[User] = relationship(back_populates="history_entries")


class DetectionLog(Base):
    __tablename__ = "detection_logs"
    __table_args__ = (
        CheckConstraint("score IS NULL OR score BETWEEN 0 AND 1", name="ck_detection_logs_score"),
        CheckConstraint("threshold BETWEEN 0 AND 1", name="ck_detection_logs_threshold"),
        CheckConstraint(
            "processing_ms IS NULL OR processing_ms >= 0", name="ck_detection_logs_processing_ms"
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    report_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("reports.id", ondelete="SET NULL")
    )
    input_reference: Mapped[str] = mapped_column(String(64), nullable=False)
    output: Mapped[list[dict[str, object]]] = mapped_column(JSONB, nullable=False)
    score: Mapped[float | None] = mapped_column(Float)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    threshold: Mapped[float] = mapped_column(Float, nullable=False)
    outcome: Mapped[str] = mapped_column(String(30), nullable=False)
    processing_ms: Mapped[float | None] = mapped_column(Float)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    user: Mapped[User] = relationship(back_populates="detection_logs")
    report: Mapped[Report | None] = relationship(back_populates="detection_logs")


Index("ix_detection_logs_user_id", DetectionLog.user_id)
Index("ix_detection_logs_report_id", DetectionLog.report_id)
Index("ix_detection_logs_timestamp", DetectionLog.timestamp)
