from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

import requests
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

STUDENT_FIELDS = ("mssv", "full_name", "email", "class", "status", "updated_at")
VALID_STATUSES = {"ACTIVE", "INACTIVE"}
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class SyncError(Exception):
    """Raised when a source response or Sync configuration is unusable."""


class RemoteCallError(SyncError):
    def __init__(
        self,
        message: str,
        *,
        status_code: int | None,
        attempts: int,
        retryable: bool,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.attempts = attempts
        self.retryable = retryable


def normalize_updated_at(value: Any) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("updated_at must be a non-empty ISO timestamp")

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError("updated_at must be a valid ISO timestamp") from error

    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)

    return parsed.isoformat(timespec="seconds")


def normalize_student(value: Any) -> dict[str, str]:
    if not isinstance(value, dict):
        raise ValueError("student record must be a JSON object")

    student: dict[str, str] = {}
    for field in STUDENT_FIELDS:
        field_value = value.get(field)
        if not isinstance(field_value, str) or not field_value.strip():
            raise ValueError(f"{field} must be a non-empty string")
        student[field] = field_value.strip()

    if student["status"] not in VALID_STATUSES:
        raise ValueError("status must be ACTIVE or INACTIVE")
    if not EMAIL_PATTERN.fullmatch(student["email"]):
        raise ValueError("email is not valid")

    student["updated_at"] = normalize_updated_at(student["updated_at"])
    return student


class JsonlLog:
    def __init__(self, path: Path) -> None:
        self.path = path

    def append(
        self,
        *,
        status: str,
        mssv: str | None,
        payload: dict[str, str] | None,
        reason: str,
        attempts: int,
        retryable: bool,
    ) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "mssv": mssv,
            "status": status,
            "reason": reason,
            "attempts": attempts,
            "retryable": retryable,
            "payload": payload,
        }
        with self.path.open("a", encoding="utf-8") as log_file:
            log_file.write(json.dumps(event, ensure_ascii=False) + "\n")

    def retryable_failures(self) -> list[dict[str, str]]:
        if not self.path.exists():
            return []

        latest_by_mssv: dict[str, dict[str, Any]] = {}
        with self.path.open("r", encoding="utf-8") as log_file:
            for line_number, line in enumerate(log_file, start=1):
                try:
                    event = json.loads(line)
                except json.JSONDecodeError as error:
                    raise SyncError(
                        f"Invalid JSON in sync log at line {line_number}"
                    ) from error

                if not isinstance(event, dict):
                    raise SyncError(f"Invalid sync log record at line {line_number}")
                mssv = event.get("mssv")
                if isinstance(mssv, str):
                    latest_by_mssv[mssv] = event

        failures = []
        for event in latest_by_mssv.values():
            payload = event.get("payload")
            if (
                event.get("status") == "FAILED"
                and event.get("retryable") is True
                and isinstance(payload, dict)
            ):
                failures.append(normalize_student(payload))
        return failures


class SyncService:
    def __init__(
        self,
        *,
        academic_url: str,
        lms_url: str,
        api_key: str,
        log: JsonlLog,
        session: Any | None = None,
        timeout: float = 5.0,
        max_retries: int = 2,
        retry_backoff: float = 0.5,
    ) -> None:
        if not api_key:
            raise SyncError("LMS_API_KEY must be configured")
        if timeout <= 0 or max_retries < 0 or retry_backoff < 0:
            raise SyncError("Invalid timeout or retry configuration")

        self.academic_url = academic_url.rstrip("/")
        self.lms_url = lms_url.rstrip("/")
        self.api_key = api_key
        self.log = log
        self.session = session or requests.Session()
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_backoff = retry_backoff

    def fetch_students(self, updated_after: str | None = None) -> list[Any]:
        params = {"updated_after": updated_after} if updated_after is not None else None
        response, attempts = self._request(
            "get",
            f"{self.academic_url}/students",
            params=params,
        )
        self._raise_for_response(response, attempts, "Academic GET /students")
        body = self._json_body(response, "Academic GET /students")

        if isinstance(body, dict) and body.get("ok") is True:
            body = body.get("data")
        elif isinstance(body, dict) and "error" in body:
            raise SyncError(f"Academic returned an error: {body['error']}")

        if not isinstance(body, list):
            raise SyncError("Academic GET /students must return a JSON array")
        return body

    def sync_students(
        self, students: list[Any]
    ) -> dict[str, int]:
        counts: Counter[str] = Counter()
        for raw_student in students:
            try:
                student = normalize_student(raw_student)
            except ValueError as error:
                mssv = raw_student.get("mssv") if isinstance(raw_student, dict) else None
                self.log.append(
                    status="SKIPPED",
                    mssv=mssv if isinstance(mssv, str) else None,
                    payload=None,
                    reason=str(error),
                    attempts=0,
                    retryable=False,
                )
                counts["SKIPPED"] += 1
                continue

            status = self._sync_student(student)
            counts[status] += 1
        return {key: counts.get(key, 0) for key in ("SUCCESS", "FAILED", "SKIPPED")}

    def retry_failed(self) -> dict[str, int]:
        return self.sync_students(self.log.retryable_failures())

    def _sync_student(self, student: dict[str, str]) -> str:
        mssv = student["mssv"]
        encoded_mssv = quote(mssv, safe="")
        headers = {"X-API-Key": self.api_key}
        try:
            response, attempts = self._request(
                "get",
                f"{self.lms_url}/users/{encoded_mssv}",
                headers=headers,
            )
            if response.status_code == 404:
                current = None
            else:
                self._raise_for_response(
                    response, attempts, f"LMS GET /users/{mssv}"
                )
                current = self._extract_data(
                    self._json_body(response, f"LMS GET /users/{mssv}"),
                    f"LMS GET /users/{mssv}",
                )

            if current is not None:
                try:
                    current_student = normalize_student(current)
                except ValueError as error:
                    raise SyncError(f"LMS returned an invalid student: {error}") from error
                if current_student == student:
                    self.log.append(
                        status="SKIPPED",
                        mssv=mssv,
                        payload=student,
                        reason="LMS already contains the same student data",
                        attempts=attempts,
                        retryable=False,
                    )
                    return "SKIPPED"

            response, attempts = self._request(
                "put",
                f"{self.lms_url}/users/{encoded_mssv}",
                json=student,
                headers=headers,
            )
            if response.status_code not in (200, 201):
                self._raise_for_response(
                    response, attempts, f"LMS PUT /users/{mssv}"
                )
                raise RemoteCallError(
                    f"LMS PUT /users/{mssv} returned unexpected HTTP "
                    f"{response.status_code}",
                    status_code=response.status_code,
                    attempts=attempts,
                    retryable=False,
                )

            self._extract_data(
                self._json_body(response, f"LMS PUT /users/{mssv}"),
                f"LMS PUT /users/{mssv}",
            )
            self.log.append(
                status="SUCCESS",
                mssv=mssv,
                payload=student,
                reason="Student synchronized",
                attempts=attempts,
                retryable=False,
            )
            return "SUCCESS"
        except RemoteCallError as error:
            self.log.append(
                status="FAILED",
                mssv=mssv,
                payload=student,
                reason=str(error),
                attempts=error.attempts,
                retryable=error.retryable,
            )
            return "FAILED"
        except SyncError as error:
            self.log.append(
                status="FAILED",
                mssv=mssv,
                payload=student,
                reason=str(error),
                attempts=0,
                retryable=False,
            )
            return "FAILED"

    def _request(
        self, method: str, url: str, **kwargs: Any
    ) -> tuple[Any, int]:
        for attempt in range(1, self.max_retries + 2):
            try:
                response = getattr(self.session, method)(
                    url,
                    timeout=self.timeout,
                    **kwargs,
                )
            except requests.RequestException as error:
                if attempt <= self.max_retries:
                    self._sleep(attempt)
                    continue
                raise RemoteCallError(
                    f"{method.upper()} {url} failed: {error}",
                    status_code=None,
                    attempts=attempt,
                    retryable=True,
                ) from error

            if response.status_code >= 500 and attempt <= self.max_retries:
                self._sleep(attempt)
                continue
            return response, attempt

        raise SyncError(f"Request retry loop ended unexpectedly for {url}")

    def _sleep(self, attempt: int) -> None:
        if self.retry_backoff:
            time.sleep(self.retry_backoff * attempt)

    @staticmethod
    def _json_body(response: Any, operation: str) -> Any:
        try:
            return response.json()
        except (ValueError, requests.exceptions.JSONDecodeError) as error:
            raise SyncError(f"{operation} returned invalid JSON") from error

    @staticmethod
    def _extract_data(body: Any, operation: str) -> Any:
        if isinstance(body, dict):
            if body.get("ok") is False:
                error = body.get("error", {})
                if isinstance(error, dict):
                    message = error.get("message", "unspecified remote error")
                else:
                    message = str(error)
                raise SyncError(f"{operation} returned an error: {message}")
            if body.get("ok") is True:
                return body.get("data")
            if "error" in body:
                raise SyncError(f"{operation} returned an error: {body['error']}")
        return body

    @staticmethod
    def _raise_for_response(response: Any, attempts: int, operation: str) -> None:
        if response.status_code < 400:
            return
        retryable = response.status_code >= 500
        try:
            body = response.json()
        except ValueError:
            body = None
        if isinstance(body, dict):
            error = body.get("error", body)
            if isinstance(error, dict):
                message = error.get("message", str(error))
            else:
                message = str(error)
        else:
            message = "remote request failed"
        raise RemoteCallError(
            f"{operation} returned HTTP {response.status_code}: {message}",
            status_code=response.status_code,
            attempts=attempts,
            retryable=retryable,
        )


def _positive_float_env(name: str, default: float) -> float:
    value = float(os.getenv(name, str(default)))
    if value <= 0:
        raise SyncError(f"{name} must be greater than zero")
    return value


def _nonnegative_int_env(name: str, default: int) -> int:
    value = int(os.getenv(name, str(default)))
    if value < 0:
        raise SyncError(f"{name} cannot be negative")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Sync Academic students to LMS.")
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--full", action="store_true", help="Fetch all Academic students.")
    modes.add_argument(
        "--updated-after",
        help="Fetch students updated after an ISO timestamp.",
    )
    modes.add_argument(
        "--retry-failed",
        action="store_true",
        help="Retry the latest retryable failures from the JSONL log.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        service = SyncService(
            academic_url=os.getenv("ACADEMIC_BASE_URL", "http://127.0.0.1:5001"),
            lms_url=os.getenv("LMS_BASE_URL", "http://127.0.0.1:5002"),
            api_key=os.getenv("LMS_API_KEY", ""),
            log=JsonlLog(
                Path(os.getenv("SYNC_LOG_FILE", str(PROJECT_ROOT / "sync" / "logs" / "sync.jsonl")))
            ),
            timeout=_positive_float_env("SYNC_TIMEOUT_SECONDS", 5.0),
            max_retries=_nonnegative_int_env("SYNC_MAX_RETRIES", 2),
            retry_backoff=float(os.getenv("SYNC_RETRY_BACKOFF_SECONDS", "0.5")),
        )
        if args.retry_failed:
            summary = service.retry_failed()
        else:
            updated_after = None if args.full else args.updated_after
            summary = service.sync_students(service.fetch_students(updated_after))
    except (SyncError, requests.RequestException, ValueError) as error:
        print(f"Sync failed: {error}", file=sys.stderr)
        return 1

    print(json.dumps(summary, ensure_ascii=False))
    return 1 if summary["FAILED"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
