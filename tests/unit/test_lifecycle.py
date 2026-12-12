"""Tests for cooperative shutdown behavior."""
import signal
import unittest
from unittest.mock import patch

from sam_runtime.lifecycle import ShutdownController


class ShutdownControllerTests(unittest.TestCase):
    def test_wait_is_interruptible_and_reports_shutdown(self):
        controller = ShutdownController()
        self.assertFalse(controller.requested)
        self.assertFalse(controller.wait(0))
        controller.request()
        self.assertTrue(controller.requested)
        self.assertTrue(controller.wait(60))

    def test_signal_handlers_are_registered_for_term_and_interrupt(self):
        controller = ShutdownController()
        with patch("sam_runtime.lifecycle.signal.signal") as register:
            controller.install_signal_handlers()
        self.assertEqual(
            [call.args[0] for call in register.call_args_list],
            [signal.SIGTERM, signal.SIGINT],
        )
        handler = register.call_args_list[0].args[1]
        handler(signal.SIGTERM, None)
        self.assertTrue(controller.requested)


if __name__ == "__main__":
    unittest.main()
