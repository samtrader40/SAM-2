"""Worker control loop.

No network adapter is enabled in this phase. The worker safely refuses unsupported
adapter keys and records a permanent failure instead of attempting an ad-hoc fetch.
"""
import logging
import os
import signal
import time
from .config import Settings
from .database import claim_one, finish_run

log = logging.getLogger("sam_runtime.worker")

class Worker:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.stopping = False
        # Explicit allow-list. It remains empty until adapters have separate security tests.
        self.adapters: dict[str, object] = {}

    def stop(self, *_args):
        self.stopping = True

    def run_once(self) -> bool:
        run = claim_one(self.settings.database_url, self.settings.worker_id,
                        self.settings.worker_lease_seconds)
        if run is None:
            return False
        config = run.get("effective_config") or {}
        adapter_key = config.get("adapter_key")
        if adapter_key not in self.adapters:
            ok = finish_run(self.settings.database_url, str(run["id"]),
                            self.settings.worker_id, "failed", "unsupported_adapter",
                            "No approved runtime adapter is registered for this endpoint")
            log.warning("run %s refused: adapter %r is not registered (finalized=%s)",
                        run["id"], adapter_key, ok)
            return True
        # Adapter execution is intentionally not enabled until a reviewed adapter
        # contract, SSRF/redirect guard, and observation persistence path are implemented.
        finish_run(self.settings.database_url, str(run["id"]), self.settings.worker_id,
                   "failed", "runtime_not_enabled", "Adapter execution is not enabled")
        return True

    def run_forever(self) -> None:
        signal.signal(signal.SIGTERM, self.stop)
        signal.signal(signal.SIGINT, self.stop)
        while not self.stopping:
            try:
                did_work = self.run_once()
            except Exception:
                log.exception("worker cycle failed")
                did_work = False
            if not did_work:
                time.sleep(self.settings.worker_poll_seconds)

def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    settings = Settings.from_env()
    worker_id = os.getenv("SAM_WORKER_ID", settings.worker_id)
    settings = Settings(**{**settings.__dict__, "worker_id": worker_id})
    Worker(settings).run_forever()

if __name__ == "__main__":
    main()
