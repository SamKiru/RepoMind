from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from backend.app.core.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Repository(Base):
    __tablename__ = "repositories"

    id = Column(Integer, primary_key=True, index=True)

    github_id = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    full_name = Column(String(255), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    url = Column(String(500), nullable=False)

    default_branch = Column(String(255))
    language = Column(String(100))
    stars = Column(Integer, default=0)

    latest_commit_sha = Column(String(100))
    last_synced_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=utc_now)

    files = relationship(
        "RepositoryFile",
        back_populates="repository",
        cascade="all, delete-orphan",
    )


class RepositoryFile(Base):
    __tablename__ = "repository_files"

    __table_args__ = (
        UniqueConstraint(
            "repository_id",
            "path",
            name="uq_repository_file_path",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    repository_id = Column(
        Integer,
        ForeignKey("repositories.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    path = Column(String(1000), nullable=False)
    github_sha = Column(String(100))
    content_hash = Column(String(64), nullable=False)

    extension = Column(String(30))
    line_count = Column(Integer, default=0)

    status = Column(String(30), default="new")
    version = Column(Integer, default=1)

    last_processed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=utc_now)

    repository = relationship(
        "Repository",
        back_populates="files",
    )
