"""Lease-aware collection worker. Live retrieval is limited to approved feed adapters."""
import hashlib
import logging
import signal
import time
from dataclasses import asdict

from .config import Settings
from .lifecycle import ShutdownController
from .database import (
    RunNotEligible, cancellation_requested, claim_one, finish_run, get_endpoint_validators,
    persist_observation, renew_lease, save_endpoint_validators,
)
from .security import UnsafeDestination
from .transport import FetchError, fetch_bounded
from .adapters.rss import FeedParseError, parse_feed
from .opportunity_extractor import extract_opportunity_candidates

log = logging.getLogger("sam_runtime.worker")


class Worker:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.shutdown = ShutdownController()
        # Explicit allowlist. No dynamic imports or adapter selection from source data.
        self.adapters = {
            "rss-v1": lambda payload: parse_feed(payload, expected_format="rss"),
            "atom-v1": lambda payload: parse_feed(payload, expected_format="atom"),
        }

    @property
    def stopping(self):
        return self.shutdown.requested

    def stop(self, *_args):
        self.shutdown.request()

    def _shutdown_run(self, run_id):
        self._finish(run_id, "failed", "transient_network",
                     "Worker shutdown interrupted this attempt; retry is safe", failed=1)

    def _finish(self, run_id, outcome, failure_class=None, safe_error=None,
                discovered=0, captured=0, failed=0, checkpoint=None):
        return finish_run(
            self.settings.database_url, run_id, self.settings.worker_id,
            outcome, failure_class, safe_error, discovered, captured, failed, checkpoint,
        )

    def run_once(self) -> bool:
        if self.shutdown.requested:
            return False
        run = claim_one(self.settings.database_url, self.settings.worker_id,
                        self.settings.worker_lease_seconds)
        if run is None:
            return False

        run_id = str(run["id"])
        config = run.get("effective_config") or {}
        if self.shutdown.requested:
            self._shutdown_run(run_id)
            return True
        if cancellation_requested(self.settings.database_url, run_id, self.settings.worker_id):
            self._finish(run_id, "cancelled", "cancelled", "Cancellation or policy hold detected")
            return True
        if not renew_lease(self.settings.database_url, run_id, self.settings.worker_id,
                           self.settings.worker_lease_seconds):
            log.warning("run %s lease could not be renewed; refusing collection", run_id)
            return True

        adapter_key = config.get("adapter_key")
        parser = self.adapters.get(adapter_key)
        endpoint_url = config.get("endpoint_url")
        revision = config.get("config_revision")
        endpoint_id = run.get("endpoint_id")
        source_id = run.get("source_id")
        parser_key = config.get("parser_key")
        parser_version = config.get("parser_version") or "rss-atom-v1"
        expected_parser = {"rss-v1": "rss", "atom-v1": "atom"}.get(adapter_key)
        if (parser is None or not endpoint_url or not endpoint_id or not source_id
                or not isinstance(revision, int) or parser_key != expected_parser
                or parser_version != "rss-atom-v1"):
            self._finish(run_id, "failed", "unsupported_adapter",
                         "Endpoint configuration or approved adapter is unavailable", failed=1)
            return True

        try:
            etag, last_modified = get_endpoint_validators(
                self.settings.database_url, str(endpoint_id), revision
            )
            if self.shutdown.requested:
                self._shutdown_run(run_id)
                return True
            if cancellation_requested(self.settings.database_url, run_id, self.settings.worker_id):
                self._finish(run_id, "cancelled", "cancelled", "Cancellation or policy hold detected")
                return True
            result = fetch_bounded(
                endpoint_url,
                max_bytes=int(config.get("max_response_bytes", 5 * 1024 * 1024)),
                timeout_seconds=min(int(config.get("timeout_seconds", 30)),
                                    self.settings.worker_lease_seconds - 10,
                                    self.settings.worker_max_fetch_seconds),
                cancel_event=self.shutdown.event,
                etag=etag,
                last_modified=last_modified,
            )
            if self.shutdown.requested:
                self._shutdown_run(run_id)
                return True
            if cancellation_requested(self.settings.database_url, run_id, self.settings.worker_id):
                self._finish(run_id, "cancelled", "cancelled", "Cancellation or policy hold detected")
                return True
            if not renew_lease(self.settings.database_url, run_id, self.settings.worker_id,
                               self.settings.worker_lease_seconds):
                log.warning("run %s lease lost after retrieval; refusing persistence", run_id)
                return True
            if result.status == 304:
                if not save_endpoint_validators(
                    self.settings.database_url, str(endpoint_id), revision, run_id, self.settings.worker_id,
                    result.headers.get("etag"), result.headers.get("last-modified"),
                ):
                    self._finish(run_id, "cancelled", "cancelled",
                                 "Endpoint configuration changed during collection")
                    return True
                self._finish(run_id, "succeeded")
                log.info("run %s unchanged (HTTP 304)", run_id)
                return True

            entries = parser(result.body)
            if cancellation_requested(self.settings.database_url, run_id, self.settings.worker_id):
                self._finish(run_id, "cancelled", "cancelled", "Cancellation or policy hold detected")
                return True
            if not renew_lease(self.settings.database_url, run_id, self.settings.worker_id,
                               self.settings.worker_lease_seconds):
                log.warning("run %s lease lost before persistence; refusing capture", run_id)
                return True

            fingerprint = hashlib.sha256(result.body).hexdigest()
            parser_version = str(config.get("parser_version") or "rss-atom-v1")
            entry_payloads = [asdict(entry) for entry in entries]
            opportunity_candidates = extract_opportunity_candidates(entry_payloads)
            if self.shutdown.requested:
                self._shutdown_run(run_id)
                return True
            payload = {"entries": entry_payloads,
                       "entry_count": len(entries), "feed_url": result.url,
                       "opportunity_candidates": opportunity_candidates,
                       "opportunity_candidate_count": len(opportunity_candidates)}
            stored = persist_observation(
                self.settings.database_url, source_id=str(source_id), run_id=run_id,
                worker_id=self.settings.worker_id, endpoint_id=str(endpoint_id),
                config_revision=revision, observed_url=result.url, http_status=result.status,
                content_type=result.headers.get("content-type"), fingerprint=fingerprint,
                parser_version=parser_version, payload=payload,
            )
            if stored is None:
                raise RuntimeError("Observation persistence did not confirm a result")
            observation_id, inserted = stored
            if not save_endpoint_validators(
                self.settings.database_url, str(endpoint_id), revision, run_id, self.settings.worker_id,
                result.headers.get("etag"), result.headers.get("last-modified"),
            ):
                self._finish(run_id, "cancelled", "cancelled",
                             "Endpoint configuration changed during collection")
                return True
            finished = self._finish(run_id, "succeeded", discovered=len(entries),
                                     captured=1 if inserted else 0)
            log.info("run %s feed processed (entries=%d, observation_new=%s, finalized=%s)",
                     run_id, len(entries), inserted, finished)
        except RunNotEligible:
            self._finish(run_id, "cancelled", "cancelled", "Run lease or endpoint eligibility changed")
        except UnsafeDestination:
            self._finish(run_id, "failed", "unsafe_url", "Source URL failed network safety policy", failed=1)
        except FetchError as exc:
            checkpoint = ({"retry_after_seconds": exc.retry_after_seconds}
                          if exc.retry_after_seconds is not None else {})
            self._finish(run_id, "failed", exc.failure_class, exc.safe_message,
                         failed=1, checkpoint=checkpoint)
        except FeedParseError:
            self._finish(run_id, "failed", "parser_contract", "Feed XML failed safe parsing", failed=1)
        except (ValueError, TypeError):
            self._finish(run_id, "failed", "invalid_configuration", "Endpoint collection configuration is invalid", failed=1)
        except Exception:
            log.error("run %s collection failed with an internal error", run_id)
            self._finish(run_id, "failed", "transient_network", "Collection failed unexpectedly", failed=1)
        return True

    def run_forever(self) -> None:
        self.shutdown.install_signal_handlers()
        while not self.stopping:
            try:
                did_work = self.run_once()
            except Exception:
                log.error("worker cycle failed; will retry next cycle")
                did_work = False
            if not did_work:
                self.shutdown.wait(self.settings.worker_poll_seconds)


def main() -> None:
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    Worker(Settings.from_env()).run_forever()


if __name__ == "__main__":
    main()
