"""Worker control loop; network adapters remain disabled until separately secured."""
import logging
import signal
import time
from .config import Settings
from .database import claim_one, cancellation_requested, finish_run

log = logging.getLogger("sam_runtime.worker")


class Worker:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.stopping = False
        # Empty by design. Adapters are enabled only after SSRF, redirect, parsing,
        # evidence persistence, and adapter-specific tests have passed.
        self.adapters: dict[str, object] = {}

    def stop(self, *_args):
        self.stopping = True

    def run_once(self) -> bool:
        run = claim_one(self.settings.database_url, self.settings.worker_id,
                        self.settings.worker_lease_seconds)
        if run is None:
            return False

        run_id = str(run["id"])
        if cancellation_requested(self.settings.database_url, run_id, self.settings.worker_id):
            finalized = finish_run(self.settings.database_url, run_id, self.settings.worker_id,
                                   "cancelled", "cancelled", "Cancellation or policy hold detected")
            log.info("run %s cancelled before adapter dispatch (finalized=%s)", run_id, finalized)
            return True

        config = run.get("effective_config") or {}
        adapter_key = config.get("adapter_key")
        if adapter_key not in self.adapters:
            finalized = finish_run(
                self.settings.database_url, run_id, self.settings.worker_id,
                "failed", "unsupported_adapter",
                "No approved runtime adapter is registered for this endpoint",
                discovered=0, captured=0, failed=1,
            )
            log.warning("run %s refused: adapter %r is not registered (finalized=%s)",
                        run_id, adapter_key, finalized)
            return True

        # Deliberately fail closed until a reviewed adapter contract is implemented.
        finalized = finish_run(
            self.settings.database_url, run_id, self.settings.worker_id,
            "failed", "runtime_not_enabled",
            "Adapter execution is not enabled in this release",
            discovered=0, captured=0, failed=1,
        )
        log.warning("run %s refused: adapter execution is not enabled (finalized=%s)",
                    run_id, finalized)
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
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    Worker(Settings.from_env()).run_forever()


if __name__ == "__main__":
    main()
