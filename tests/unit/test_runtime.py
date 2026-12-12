"""Unit tests for the SAM-2 scheduler and worker process boundaries."""
import unittest
from unittest.mock import patch
from sam_runtime.config import Settings
from sam_runtime.scheduler import Scheduler
from sam_runtime.worker import Worker
from sam_runtime.database import RunNotEligible


def settings():
    return Settings(database_url="postgresql://sam:secret@localhost/sam")


class SettingsTests(unittest.TestCase):
    def test_rejects_non_postgres_database(self):
        with self.assertRaises(ValueError):
            Settings(database_url="sqlite:///sam.db")

    def test_rejects_unsafe_runtime_bounds(self):
        with self.assertRaises(ValueError):
            Settings(database_url="postgresql://localhost/sam", scheduler_batch_size=501)
        with self.assertRaises(ValueError):
            Settings(database_url="postgresql://localhost/sam", worker_lease_seconds=5)
        with self.assertRaises(ValueError):
            Settings(database_url="postgresql://localhost/sam", worker_max_fetch_seconds=301)

    def test_accepts_defaults(self):
        cfg = settings()
        self.assertEqual(cfg.scheduler_batch_size, 50)
        self.assertEqual(cfg.worker_lease_seconds, 120)
        self.assertEqual(cfg.worker_max_fetch_seconds, 30)


class SchedulerTests(unittest.TestCase):
    def test_scheduler_exits_without_starting_another_cycle_after_stop(self):
        scheduler = Scheduler(settings())
        scheduler.shutdown.install_signal_handlers = lambda: None
        calls = []
        def one_cycle():
            calls.append("cycle")
            scheduler.stop()
            return 0
        scheduler.run_once = one_cycle
        scheduler.run_forever()
        self.assertEqual(calls, ["cycle"])

    @patch("sam_runtime.scheduler.enqueue_due", return_value=3)
    @patch("sam_runtime.scheduler.process_retries", return_value=2)
    @patch("sam_runtime.scheduler.recover_expired_leases", return_value=1)
    def test_cycle_runs_recovery_retry_then_enqueue(self, recover, retry, enqueue):
        scheduler = Scheduler(settings())
        self.assertEqual(scheduler.run_once(), 3)
        recover.assert_called_once_with(settings().database_url, 100)
        retry.assert_called_once_with(settings().database_url, 100, 5, 30, 3600)
        enqueue.assert_called_once_with(settings().database_url, 50, 30)


class WorkerTests(unittest.TestCase):
    @patch("sam_runtime.worker.finish_run", return_value=True)
    @patch("sam_runtime.worker.cancellation_requested", return_value=False)
    @patch("sam_runtime.worker.claim_one", return_value=None)
    def test_empty_queue_is_idle(self, claim, cancelled, finish):
        self.assertFalse(Worker(settings()).run_once())
        finish.assert_not_called()

    @patch("sam_runtime.worker.finish_run", return_value=True)
    @patch("sam_runtime.worker.renew_lease", return_value=True)
    @patch("sam_runtime.worker.cancellation_requested", return_value=False)
    @patch("sam_runtime.worker.claim_one", return_value={
        "id": "run-1", "effective_config": {"adapter_key": "unknown"}
    })
    def test_unregistered_adapter_fails_closed(self, claim, cancelled, renew, finish):
        worker = Worker(settings())
        self.assertTrue(worker.run_once())
        finish.assert_called_once()
        args = finish.call_args.args
        self.assertEqual(args[3], "failed")
        self.assertEqual(args[4], "unsupported_adapter")

    def test_worker_loop_exits_after_shutdown_without_second_claim(self):
        worker = Worker(settings())
        worker.shutdown.install_signal_handlers = lambda: None
        calls = []
        def one_cycle():
            calls.append("cycle")
            worker.stop()
            return False
        worker.run_once = one_cycle
        worker.run_forever()
        self.assertEqual(calls, ["cycle"])

    @patch("sam_runtime.worker.claim_one")
    def test_shutdown_before_claim_does_not_take_new_work(self, claim):
        worker = Worker(settings())
        worker.stop()
        self.assertFalse(worker.run_once())
        claim.assert_not_called()

    @patch("sam_runtime.worker.finish_run", return_value=True)
    @patch("sam_runtime.worker.cancellation_requested", return_value=False)
    @patch("sam_runtime.worker.claim_one", return_value={
        "id": "run-shutdown-after-claim", "effective_config": {"adapter_key": "rss-v1"}
    })
    def test_shutdown_observed_after_claim_marks_attempt_retryable(self, claim, cancelled, finish):
        worker = Worker(settings())
        def claim_then_stop(*args, **kwargs):
            worker.stop()
            return claim.return_value
        claim.side_effect = claim_then_stop
        self.assertTrue(worker.run_once())
        self.assertEqual(finish.call_args.args[3], "failed")
        self.assertEqual(finish.call_args.args[4], "transient_network")
        self.assertIn("shutdown", finish.call_args.args[5].lower())

    @patch("sam_runtime.worker.finish_run", return_value=True)
    @patch("sam_runtime.worker.cancellation_requested", return_value=True)
    @patch("sam_runtime.worker.claim_one", return_value={
        "id": "run-2", "effective_config": {"adapter_key": "rss-v1"}
    })
    def test_policy_or_cancellation_gate_precedes_adapter_dispatch(self, claim, cancelled, finish):
        worker = Worker(settings())
        self.assertTrue(worker.run_once())
        self.assertEqual(finish.call_args.args[3], "cancelled")
        self.assertEqual(finish.call_args.args[4], "cancelled")


    @patch("sam_runtime.worker.finish_run", return_value=True)
    @patch("sam_runtime.worker.persist_observation", return_value=("observation-1", True))
    @patch("sam_runtime.worker.save_endpoint_validators", return_value=True)
    @patch("sam_runtime.worker.fetch_bounded")
    @patch("sam_runtime.worker.get_endpoint_validators", return_value=(None, None))
    @patch("sam_runtime.worker.renew_lease", return_value=True)
    @patch("sam_runtime.worker.cancellation_requested", return_value=False)
    @patch("sam_runtime.worker.claim_one", return_value={
        "id": "run-3", "source_id": "source-1", "endpoint_id": "endpoint-1",
        "effective_config": {
            "adapter_key": "rss-v1", "parser_key": "rss", "endpoint_url": "https://example.org/feed",
            "config_revision": 1, "max_response_bytes": 4096,
            "timeout_seconds": 300, "parser_version": "rss-atom-v1"
        }
    })
    def test_registered_feed_adapter_persists_one_immutable_observation(
        self, claim, cancelled, renew, validators, fetch, save, persist, finish
    ):
        from sam_runtime.transport import FetchResult
        fetch.return_value = FetchResult(
            200, "https://example.org/feed",
            {"content-type": "application/rss+xml", "etag": '"v1"'},
            b'<rss><channel><item><title>Opportunity</title></item></channel></rss>',
        )
        worker = Worker(settings())
        self.assertTrue(worker.run_once())
        persist.assert_called_once()
        self.assertEqual(fetch.call_args.kwargs["timeout_seconds"], 30)
        self.assertIs(fetch.call_args.kwargs["cancel_event"], worker.shutdown.event)
        self.assertEqual(persist.call_args.kwargs["source_id"], "source-1")
        self.assertEqual(persist.call_args.kwargs["worker_id"], settings().worker_id)
        self.assertEqual(persist.call_args.kwargs["payload"]["entry_count"], 1)
        self.assertEqual(finish.call_args.kwargs["outcome"] if finish.call_args.kwargs else finish.call_args.args[3], "succeeded")



    @patch("sam_runtime.worker.finish_run", return_value=True)
    @patch("sam_runtime.worker.get_endpoint_validators", side_effect=RunNotEligible())
    @patch("sam_runtime.worker.renew_lease", return_value=True)
    @patch("sam_runtime.worker.cancellation_requested", return_value=False)
    @patch("sam_runtime.worker.claim_one", return_value={
        "id": "run-stale", "source_id": "source-1", "endpoint_id": "endpoint-1",
        "effective_config": {
            "adapter_key": "rss-v1", "parser_key": "rss",
            "endpoint_url": "https://example.org/feed", "config_revision": 2
        }
    })
    def test_stale_endpoint_revision_is_cancelled_not_retried(
        self, claim, cancelled, renew, validators, finish
    ):
        worker = Worker(settings())
        self.assertTrue(worker.run_once())
        self.assertEqual(finish.call_args.args[3], "cancelled")
        self.assertEqual(finish.call_args.args[4], "cancelled")


    @patch("sam_runtime.worker.finish_run", return_value=True)
    @patch("sam_runtime.worker.persist_observation")
    @patch("sam_runtime.worker.save_endpoint_validators", return_value=True)
    @patch("sam_runtime.worker.fetch_bounded")
    @patch("sam_runtime.worker.get_endpoint_validators", return_value=('"old"', None))
    @patch("sam_runtime.worker.renew_lease", return_value=True)
    @patch("sam_runtime.worker.cancellation_requested", return_value=False)
    @patch("sam_runtime.worker.claim_one", return_value={
        "id": "run-304", "source_id": "source-1", "endpoint_id": "endpoint-1",
        "effective_config": {
            "adapter_key": "rss-v1", "parser_key": "rss",
            "endpoint_url": "https://example.org/feed", "config_revision": 1,
            "max_response_bytes": 4096, "timeout_seconds": 30,
            "parser_version": "rss-atom-v1"
        }
    })
    def test_http_304_finishes_without_new_observation(
        self, claim, cancelled, renew, validators, fetch, save, persist, finish
    ):
        from sam_runtime.transport import FetchResult
        fetch.return_value = FetchResult(304, "https://example.org/feed", {"etag": '"old"'}, b"")
        self.assertTrue(Worker(settings()).run_once())
        persist.assert_not_called()
        self.assertEqual(finish.call_args.args[3], "succeeded")

    @patch("sam_runtime.worker.finish_run", return_value=True)
    @patch("sam_runtime.worker.persist_observation")
    @patch("sam_runtime.worker.save_endpoint_validators")
    @patch("sam_runtime.worker.fetch_bounded")
    @patch("sam_runtime.worker.get_endpoint_validators", return_value=(None, None))
    @patch("sam_runtime.worker.renew_lease", return_value=True)
    @patch("sam_runtime.worker.cancellation_requested", side_effect=[False, False, True])
    @patch("sam_runtime.worker.claim_one", return_value={
        "id": "run-cancel-after-fetch", "source_id": "source-1", "endpoint_id": "endpoint-1",
        "effective_config": {
            "adapter_key": "rss-v1", "parser_key": "rss",
            "endpoint_url": "https://example.org/feed", "config_revision": 1
        }
    })
    def test_cancellation_after_fetch_prevents_persistence(
        self, claim, cancelled, renew, validators, fetch, save, persist, finish
    ):
        from sam_runtime.transport import FetchResult
        fetch.return_value = FetchResult(
            200, "https://example.org/feed", {"content-type": "application/rss+xml"},
            b"<rss><channel><item><title>Fixture</title></item></channel></rss>",
        )
        self.assertTrue(Worker(settings()).run_once())
        persist.assert_not_called()
        save.assert_not_called()
        self.assertEqual(finish.call_args.args[3], "cancelled")

    @patch("sam_runtime.worker.finish_run", return_value=True)
    @patch("sam_runtime.worker.fetch_bounded")
    @patch("sam_runtime.worker.renew_lease", return_value=False)
    @patch("sam_runtime.worker.cancellation_requested", return_value=False)
    @patch("sam_runtime.worker.claim_one", return_value={
        "id": "run-lease-lost", "effective_config": {"adapter_key": "rss-v1"}
    })
    def test_lease_renewal_failure_refuses_network_access(
        self, claim, cancelled, renew, fetch, finish
    ):
        self.assertTrue(Worker(settings()).run_once())
        fetch.assert_not_called()
        finish.assert_not_called()

    @patch("sam_runtime.worker.finish_run", return_value=True)
    @patch("sam_runtime.worker.fetch_bounded")
    @patch("sam_runtime.worker.get_endpoint_validators", return_value=(None, None))
    @patch("sam_runtime.worker.renew_lease", return_value=True)
    @patch("sam_runtime.worker.cancellation_requested", return_value=False)
    @patch("sam_runtime.worker.claim_one", return_value={
        "id": "run-unsafe", "source_id": "source-1", "endpoint_id": "endpoint-1",
        "effective_config": {
            "adapter_key": "rss-v1", "parser_key": "rss",
            "endpoint_url": "https://127.0.0.1/feed", "config_revision": 1
        }
    })
    def test_unsafe_destination_is_terminal_failure(self, claim, cancelled, renew, validators, fetch, finish):
        from sam_runtime.security import UnsafeDestination
        fetch.side_effect = UnsafeDestination("private resolver detail")
        self.assertTrue(Worker(settings()).run_once())
        self.assertEqual(finish.call_args.args[3], "failed")
        self.assertEqual(finish.call_args.args[4], "unsafe_url")

    @patch("sam_runtime.worker.finish_run", return_value=True)
    @patch("sam_runtime.worker.fetch_bounded")
    @patch("sam_runtime.worker.get_endpoint_validators", return_value=(None, None))
    @patch("sam_runtime.worker.renew_lease", return_value=True)
    @patch("sam_runtime.worker.cancellation_requested", return_value=False)
    @patch("sam_runtime.worker.claim_one", return_value={
        "id": "run-retry-after", "source_id": "source-1", "endpoint_id": "endpoint-1",
        "effective_config": {
            "adapter_key": "rss-v1", "parser_key": "rss",
            "endpoint_url": "https://example.org/feed", "config_revision": 1
        }
    })
    def test_retry_after_hint_is_persisted_in_run_checkpoint(self, claim, cancelled, renew, validators, fetch, finish):
        from sam_runtime.transport import FetchError
        fetch.side_effect = FetchError("rate_limited", "Source rate limit requested a pause", 90)
        self.assertTrue(Worker(settings()).run_once())
        self.assertEqual(finish.call_args.args[4], "rate_limited")
        self.assertEqual(finish.call_args.args[9], {"retry_after_seconds": 90})

if __name__ == "__main__":
    unittest.main()
