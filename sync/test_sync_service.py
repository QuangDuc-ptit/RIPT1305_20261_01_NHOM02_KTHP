import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from sync_service import JsonlLog, SyncService


STUDENT = {
    "mssv": "SV001",
    "full_name": "Nguyen Van A",
    "email": "a@uni.edu.vn",
    "class": "KTPM01",
    "status": "ACTIVE",
    "updated_at": "2026-12-03T10:00:00Z",
}


class FakeResponse:
    def __init__(self, status_code, body):
        self.status_code = status_code
        self.body = body

    def json(self):
        return self.body


class SyncServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.log_path = Path(self.temp_dir.name) / "sync.jsonl"

    def tearDown(self):
        self.temp_dir.cleanup()

    def make_service(self, session, max_retries=0):
        return SyncService(
            academic_url="http://academic",
            lms_url="http://lms",
            api_key="local-test-key",
            log=JsonlLog(self.log_path),
            session=session,
            max_retries=max_retries,
            retry_backoff=0,
        )

    def read_events(self):
        return [
            json.loads(line)
            for line in self.log_path.read_text(encoding="utf-8").splitlines()
        ]

    def test_normalizes_utc_timestamp_and_skips_identical_lms_record(self):
        expected = dict(STUDENT, updated_at="2026-12-03T10:00:00")
        session = Mock()
        session.get.return_value = FakeResponse(
            200, {"ok": True, "data": expected}
        )
        service = self.make_service(session)

        summary = service.sync_students([STUDENT])

        self.assertEqual(summary, {"SUCCESS": 0, "FAILED": 0, "SKIPPED": 1})
        session.put.assert_not_called()
        self.assertEqual(self.read_events()[0]["status"], "SKIPPED")

    def test_retries_transient_lms_error_then_succeeds(self):
        session = Mock()
        session.get.return_value = FakeResponse(404, {"ok": False})
        session.put.side_effect = [
            FakeResponse(503, {"error": "temporarily unavailable"}),
            FakeResponse(201, {"ok": True, "data": dict(STUDENT, updated_at="2026-12-03T10:00:00")}),
        ]
        service = self.make_service(session, max_retries=1)

        summary = service.sync_students([STUDENT])

        self.assertEqual(summary, {"SUCCESS": 1, "FAILED": 0, "SKIPPED": 0})
        self.assertEqual(session.put.call_count, 2)
        self.assertEqual(self.read_events()[0]["attempts"], 2)

    def test_invalid_student_is_skipped_without_calling_lms(self):
        invalid = dict(STUDENT, email="not-an-email")
        session = Mock()
        service = self.make_service(session)

        summary = service.sync_students([invalid])

        self.assertEqual(summary, {"SUCCESS": 0, "FAILED": 0, "SKIPPED": 1})
        session.get.assert_not_called()
        self.assertIn("email", self.read_events()[0]["reason"])

    def test_retry_failed_replays_saved_payload_and_clears_latest_failure(self):
        first_session = Mock()
        first_session.get.return_value = FakeResponse(404, {"ok": False})
        first_session.put.return_value = FakeResponse(
            503, {"error": "temporarily unavailable"}
        )
        first = self.make_service(first_session)
        first.sync_students([STUDENT])
        self.assertEqual(self.read_events()[0]["status"], "FAILED")
        self.assertTrue(self.read_events()[0]["retryable"])

        retry_session = Mock()
        retry_session.get.return_value = FakeResponse(404, {"ok": False})
        retry_session.put.return_value = FakeResponse(
            201, {"ok": True, "data": dict(STUDENT, updated_at="2026-12-03T10:00:00")}
        )
        retry = self.make_service(retry_session)

        summary = retry.retry_failed()

        self.assertEqual(summary, {"SUCCESS": 1, "FAILED": 0, "SKIPPED": 0})
        self.assertEqual([event["status"] for event in self.read_events()], ["FAILED", "SUCCESS"])
        self.assertEqual(retry.log.retryable_failures(), [])

    def test_fetch_accepts_current_academic_array_response(self):
        session = Mock()
        session.get.return_value = FakeResponse(200, [STUDENT])
        service = self.make_service(session)

        students = service.fetch_students("2026-12-01T00:00:00")

        self.assertEqual(students, [STUDENT])
        session.get.assert_called_once()
        self.assertEqual(
            session.get.call_args.kwargs["params"],
            {"updated_after": "2026-12-01T00:00:00"},
        )


if __name__ == "__main__":
    unittest.main()
