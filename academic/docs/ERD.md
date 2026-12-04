# Academic ERD

## Scope

Academic owns the authoritative student profile used by the integration project. The current module stores student profiles in TiDB database `academic_db`.

```mermaid
erDiagram
    STUDENTS {
        varchar mssv PK
        varchar full_name
        varchar email UK
        varchar class
        varchar status
        datetime updated_at
    }
```

## Table: `students`

| Column | Type | Required | Constraint / meaning |
|---|---|---:|---|
| `mssv` | `VARCHAR(32)` | Yes | Primary key; student identifier. |
| `full_name` | `VARCHAR(255)` | Yes | Student's display name. |
| `email` | `VARCHAR(320)` | Yes | Unique email address. |
| `class` | `VARCHAR(100)` | Yes | Class code; quoted in SQL because it is a keyword in some SQL dialects. |
| `status` | `VARCHAR(32)` | Yes | Student status; defaults to `ACTIVE`. |
| `updated_at` | `DATETIME` | Yes | UTC timestamp of the most recent profile change; indexed by the non-unique `idx_students_updated_at` index for incremental update queries. |

The table has no foreign-key relationship in the TV2 Academic scope. Other systems identify the student by `mssv` through the agreed integration contract.
