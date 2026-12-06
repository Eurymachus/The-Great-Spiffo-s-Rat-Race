import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import AsyncMock, patch

from django.test import SimpleTestCase

from .views import AsyncNotificationEventStream


class NotificationDrainTests(SimpleTestCase):
    async def test_existing_stream_ends_after_private_stop_signal(self):
        with TemporaryDirectory() as directory:
            stop_file = Path(directory) / "web.stop"
            environment = {
                "RR_PROCESS_STOP_FILE": str(stop_file),
                "RR_PROCESS_STOP_TOKEN": "expected-stop-token",
            }

            async def send_stop(_seconds):
                stop_file.write_text("expected-stop-token", encoding="utf-8")

            state = AsyncMock(return_value=(0, "", ""))
            with (
                patch.dict(os.environ, environment),
                patch("registry.views._notification_stream_state", state),
                patch("registry.views.asyncio.sleep", side_effect=send_stop),
            ):
                stream = aiter(AsyncNotificationEventStream("staging-test"))
                self.assertEqual(await anext(stream), b"event: ready\ndata: {}\n\n")
                self.assertEqual(await anext(stream), b"event: notifications-changed\ndata: {}\n\n")
                with self.assertRaises(StopAsyncIteration):
                    await anext(stream)
            state.assert_awaited_once_with("staging-test")

    async def test_new_stream_on_stopping_process_does_not_poll(self):
        with (
            patch("registry.views.stop_requested", return_value=True),
            patch("registry.views._notification_stream_state", new_callable=AsyncMock) as state,
        ):
            with self.assertRaises(StopAsyncIteration):
                await anext(aiter(AsyncNotificationEventStream("staging-test")))
        state.assert_not_awaited()
