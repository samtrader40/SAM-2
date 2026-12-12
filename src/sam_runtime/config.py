"""Validated environment-based runtime configuration."""
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    database_url: str
    scheduler_poll_seconds: float = 20.0
    scheduler_batch_size: int = 50
    scheduler_jitter_seconds: int = 30
    worker_poll_seconds: float = 2.0
    worker_lease_seconds: int = 120
    worker_max_fetch_seconds: int = 30
    worker_id: str = "sam2-worker"

    def __post_init__(self) -> None:
        if not self.database_url.startswith(("postgresql://", "postgres://")):
            raise ValueError("database_url must use PostgreSQL")
        if self.scheduler_poll_seconds <= 0 or self.worker_poll_seconds <= 0:
            raise ValueError("poll intervals must be greater than zero")
        if not 1 <= self.scheduler_batch_size <= 500:
            raise ValueError("scheduler_batch_size must be between 1 and 500")
        if not 0 <= self.scheduler_jitter_seconds <= 300:
            raise ValueError("scheduler_jitter_seconds must be between 0 and 300")
        if not 15 <= self.worker_lease_seconds <= 3600:
            raise ValueError("worker_lease_seconds must be between 15 and 3600")
        if not 1 <= self.worker_max_fetch_seconds <= 300:
            raise ValueError("worker_max_fetch_seconds must be between 1 and 300")
        if not self.worker_id.strip():
            raise ValueError("worker_id cannot be empty")

    @classmethod
    def from_env(cls) -> "Settings":
        database_url = os.environ.get("SAM_DATABASE_URL", "").strip()
        if not database_url:
            raise ValueError("SAM_DATABASE_URL is required")
        return cls(
            database_url=database_url,
            scheduler_poll_seconds=float(os.getenv("SAM_SCHEDULER_POLL_SECONDS", "20")),
            scheduler_batch_size=int(os.getenv("SAM_SCHEDULER_BATCH_SIZE", "50")),
            scheduler_jitter_seconds=int(os.getenv("SAM_SCHEDULER_JITTER_SECONDS", "30")),
            worker_poll_seconds=float(os.getenv("SAM_WORKER_POLL_SECONDS", "2")),
            worker_lease_seconds=int(os.getenv("SAM_WORKER_LEASE_SECONDS", "120")),
            worker_max_fetch_seconds=int(os.getenv("SAM_WORKER_MAX_FETCH_SECONDS", "30")),
            worker_id=os.getenv("SAM_WORKER_ID", "sam2-worker"),
        )
