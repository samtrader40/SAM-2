"""Environment-based runtime configuration."""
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
    worker_id: str = "sam2-worker"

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
            worker_id=os.getenv("SAM_WORKER_ID", "sam2-worker"),
        )
