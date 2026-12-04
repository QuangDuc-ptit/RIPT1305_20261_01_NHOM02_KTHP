# Academic API Contract

Base URL for local development: `http://127.0.0.1:5001`. All successful responses and documented errors use JSON. Timestamps are UTC ISO 8601 values ending in `Z`.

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

## `GET /students`

Returns an array of student objects, sorted by `mssv`.

Optional query parameter: `updated_after=<ISO-8601 timestamp>`. When supplied, returns records whose `updated_at` is strictly later than that instant, sorted by `updated_at` and `mssv`.

| Status | Response |
|---:|---|
| 200 | JSON array; empty array when no records match. |
| 400 | `{"error":"Invalid updated_after timestamp"}` for an invalid timestamp. |
| 500 | `{"error":"Database connection failed"}` or `{"error":"Database operation failed"}`. |

## `GET /students/{mssv}`

Returns one student object.

| Status | Response |
|---:|---|
| 200 | Student object. |
| 404 | `{"error":"Student not found"}`. |
| 500 | JSON database error. |

## `PUT /students/{mssv}`

Accepts a JSON object with one or more of `full_name`, `email`, `class`, and `status`. Each supplied updatable value must be a non-empty string. Unrecognized keys are ignored when at least one supported field is supplied. `mssv` and `updated_at` cannot be changed through this endpoint.

Example request:

```json
{"email":"new.address@uni.edu.vn"}
```

The server updates `updated_at`, commits the transaction, and returns the updated student object.

| Status | Response |
|---:|---|
| 200 | Updated student object. |
| 400 | JSON error for invalid body/fields or duplicate email (`Email already exists`). |
| 404 | `{"error":"Student not found"}`. |
| 500 | JSON database error. |

## Integration note

These routes and response shapes reflect the current TV2 code. Compare them with the group's confirmed API agreement before integration; that agreement was not present in the Academic folder during implementation.
