# Academic API Contract

Base URL for local development: `http://127.0.0.1:5001`. All responses are JSON.

## Response format

Successful responses use the shared envelope:

```json
{
  "ok": true,
  "data": {}
}
```

`data` is an array for a student list and an object for a single student.
Errors use this envelope:

```json
{
  "ok": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid updated_after timestamp"
  }
}
```

Error responses do not include stack traces, database details, or connection information.

## Student representation

```json
{
  "mssv": "SV001",
  "full_name": "Nguyen Minh An",
  "email": "an.nguyen@uni.edu.vn",
  "class": "CTK45A",
  "status": "ACTIVE",
  "updated_at": "2026-12-04T10:00:00Z"
}
```

Timestamps are UTC ISO 8601 strings ending in `Z`.

## `GET /students`

Returns students sorted by `mssv` when no query parameter is supplied.

Optional query parameter: `updated_after=<ISO-8601 timestamp>`. When supplied, returns records whose `updated_at` is strictly later than that instant, sorted by `updated_at` and `mssv`.

| Status | Response |
|---:|---|
| 200 | `{"ok":true,"data":[...]}`; `data` is an empty array when no records match. |
| 400 | `VALIDATION_ERROR` when `updated_after` is invalid. |
| 500 | `INTERNAL_SERVER_ERROR` when the database connection or operation fails. |

## `GET /students/{mssv}`

Returns one student object.

| Status | Response |
|---:|---|
| 200 | `{"ok":true,"data":{...}}` with the student. |
| 404 | `NOT_FOUND` when the MSSV does not exist. |
| 500 | `INTERNAL_SERVER_ERROR` when the database connection or operation fails. |

## `PUT /students/{mssv}`

Accepts a JSON object with one or more of `full_name`, `email`, `class`, and `status`. Each supplied updatable value must be a non-empty string. Unrecognized keys are ignored when at least one supported field is supplied. The MSSV comes from the URL; it is not required in the body. `updated_at` is set by Academic and cannot be changed by the client.

Example request:

```json
{"email":"new.address@uni.edu.vn"}
```

The server updates `updated_at`, commits the transaction, and returns the updated student object.

| Status | Response |
|---:|---|
| 200 | `{"ok":true,"data":{...}}` with the updated student. |
| 400 | `VALIDATION_ERROR` for an invalid body or fields, or when the email already exists. |
| 404 | `NOT_FOUND` when the MSSV does not exist. |
| 500 | `INTERNAL_SERVER_ERROR` when the database connection or operation fails. |

## Error codes

| HTTP | `error.code` | When used |
|---:|---|---|
| 400 | `VALIDATION_ERROR` | Invalid timestamp or request body/fields; duplicate email. |
| 404 | `NOT_FOUND` | Student MSSV was not found. |
| 500 | `INTERNAL_SERVER_ERROR` | Database connection or operation failed. The response message is generic. |
