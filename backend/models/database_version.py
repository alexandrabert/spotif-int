from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


class DatabaseVersion(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    version: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
