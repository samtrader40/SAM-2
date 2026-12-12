"""Database-backed scheduler. It enqueues work and never fetches source URLs."""
import logging
import signal
import time
from .config import Settings
from .database import enqueue_due, process_retries, recover_expired_leases
from .opportunity_processor import process_batch as process_opportunity_intake

log = logging.getLogger("sam_runtime.scheduler")


class Scheduler:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.stopping = False

    def stop(self, *_args):
        self.stopping = True

    def run_once(self) -> int:
        recovered = recover_expired_leases(self.settings.database_url, 100)
        retried = process_retries(self.settings.database_url, 100, 5, 30, 3600)
        enqueued = enqueue_due(
            self.settings.database_url,
            self.settings.scheduler_batch_size,
            self.settings.scheduler_jitter_seconds,
        )
        log.info("scheduler cycle: recovered=%d retried=%d enqueued=%d",
                 recovered, retried, enqueued)
        # Candidate intake is an independent downstream stage: failures here
        # must never change the source-collection scheduler outcome.
        try:
            intake = process_opportunity_intake(self.settings.database_url, batch_size=25)
            log.info("opportunity intake cycle: %s", intake)
        except Exception:
            log.exception("opportunity intake cycle failed; collection scheduling remains healthy")
        return enqueued

    def run_forever(self) -> None:
        signal.signal(signal.SIGTERM, self.stop)
        signal.signal(signal.SIGINT, self.stop)
        while not self.stopping:
            started = time.monotonic()
            try:
                self.run_once()
            except Exception:
                log.exception("scheduler cycle failed; will retry next cycle")
            delay = max(0.1, self.settings.scheduler_poll_seconds - (time.monotonic() - started))
            self.stopping = self._sleep(delay)

    def _sleep(self, seconds: float) -> bool:
        deadline = time.monotonic() + seconds
        while not self.stopping and time.monotonic() < deadline:
            time.sleep(min(0.25, deadline - time.monotonic()))
        return self.stopping


def main() -> None:
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    Scheduler(Settings.from_env()).run_forever()


if __name__ == "__main__":
    main()
