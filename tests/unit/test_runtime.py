"""Unit tests for the SAM-2 scheduler and worker process boundaries."""
import unittest
from unittest.mock import patch
from sam_runtime.config import Settings
from sam_runtime.scheduler import Scheduler
from sam_runtime.worker import Worker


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

    def test_accepts_defaults(self):
        cfg = settings()
        self.assertEqual(cfg.scheduler_batch_size, 50)
        self.assertEqual(cfg.worker_lease_seconds, 120)


class SchedulerTests(unittest.TestCase):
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
    @patch("sam_runtime.worker.cancellation_requested", return_value=False)
    @patch("sam_runtime.worker.claim_one", return_value={
        "id": "run-1", "effective_config": {"adapter_key": "rss-v1"}
    })
    def test_unregistered_adapter_fails_closed(self, claim, cancelled, finish):
        worker = Worker(settings())
        self.assertTrue(worker.run_once())
        finish.assert_called_once()
        args = finish.call_args.args
        self.assertEqual(args[3], "failed")
        self.assertEqual(args[4], "unsupported_adapter")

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


if __name__ == "__main__":
    unittest.main()
