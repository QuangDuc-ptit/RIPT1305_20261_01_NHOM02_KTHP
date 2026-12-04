# Academic – TV2

Academic is the student-profile service for the systems integration project. TV2 owns the authoritative student record; TV1 Sync can read changes through the API, and TV3 LMS can consume them under the group's integration agreement.

## Technology

- Python and Flask
- TiDB Cloud using PyMySQL
- `.env` configuration loaded with `python-dotenv`
- TLS certificate and hostname verification for TiDB

`academic.db`, if present, is retained only as a legacy backup. The API, seed script, and inconsistency demo use TiDB and do not read that SQLite file.

## Project structure

```text
academic/
├── app.py
├── schema.sql
├── seed.py
├── make_inconsistency.py
├── requirements.txt
├── .env                 # local secrets; do not commit
├── academic.db          # legacy backup only, if present
└── docs/
    ├── API_CONTRACT.md
    └── ERD.md
```

## Setup

1. Create and activate a Python virtual environment using your normal Python workflow.
2. Install dependencies with `pip install -r requirements.txt`.
3. Configure `.env` with these variable names. Keep actual secret values local:

   ```dotenv
   TIDB_HOST=your-cluster-host
   TIDB_PORT=4000
   TIDB_USER=your-database-user
   TIDB_PASSWORD=your-database-password
   TIDB_CA=path/to/ca.pem
   ```

   The configured user needs access to `academic_db`. TLS CA and server identity verification are enabled by the application.

4. In a TiDB SQL session, execute `schema.sql` to create the database and `students` table. This step changes the target database; do it only in the intended environment.
5. To load the 12 demonstration records when needed, run `python seed.py`. This is an insert-only seed and will fail on duplicate MSSV or email; it is not run automatically.
6. Start the local API with `python app.py`. It listens at `http://127.0.0.1:5001`.

## API

- `GET /students` – list students.
- `GET /students?updated_after=2026-12-04T10:00:00Z` – list records changed strictly after the given ISO 8601 instant.
- `GET /students/{mssv}` – retrieve one student.
- `PUT /students/{mssv}` – update one or more of `full_name`, `email`, `class`, `status`.

Responses and status codes are documented in [docs/API_CONTRACT.md](docs/API_CONTRACT.md). The group should compare this contract with its confirmed integration agreement before connecting TV1 and TV3.

## Data inconsistency demonstration

After the demo records exist in TiDB, `python make_inconsistency.py` changes the four configured Academic emails (SV002, SV004, SV006, SV008) in one transaction and updates their timestamps. Any pre-existing LMS copies remain unchanged until the integration flow synchronizes them. Run this only in a demo environment where those records exist and you intend to update them. The script is not run automatically.

## Operational notes

- The application, seed, and inconsistency script all connect to TiDB via `app.get_db()`.
- No command in this repository automatically creates or modifies external LMS data.
- Do not commit `.env` or expose its values in logs or reports.
