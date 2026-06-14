# Project 2 — Database Integration (CRUD)

Connect the API to a database so data persists past a server restart. Implements
Create, Read, Update, and Delete on a `User` resource through an ORM, with data
integrity enforced at the database level.

## Goal

Permanently store user records and prevent duplicate entries.

## Key ideas

- **Persistence over volatile memory** — rows committed to disk survive crashes.
- **SQL for structured user data** — relational schema + integrity checks.
- **ORM (SQLAlchemy)** — parameterized queries, no hand-written SQL strings.
- **Schema constraints** — `UNIQUE` email, `CHECK (age >= 0)`, `NOT NULL`.
- **409 Conflict** — a `UNIQUE` violation is translated to HTTP 409.

## User schema

| Column       | Type        | Notes                          |
| ------------ | ----------- | ------------------------------ |
| `id`         | BIGINT      | Primary key, auto-increment    |
| `email`      | VARCHAR(255)| Unique, indexed                |
| `age`        | INTEGER     | `CHECK (age >= 0)`             |
| `is_active`  | BOOLEAN     | Defaults to `TRUE`            |
| `created_at` | TIMESTAMPTZ | Stored in UTC                  |

## Endpoints

| Method | Path          | Action       | Status        |
| ------ | ------------- | ------------ | ------------- |
| POST   | `/users`      | Create       | 201 / 409     |
| GET    | `/users`      | List         | 200           |
| GET    | `/users/{id}` | Read one     | 200 / 404     |
| PATCH  | `/users/{id}` | Update       | 200 / 404 / 409 |
| DELETE | `/users/{id}` | Delete       | 204 / 404     |

## Run

You need a PostgreSQL database. Quick local instance with Docker:

```bash
docker run --name decode-pg -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=decodelabs -p 5432:5432 -d postgres
```

Then:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # adjust DATABASE_URL if needed
uvicorn main:app --reload
```

Tables are created automatically on startup. Docs at <http://localhost:8000/docs>.

## CRUD lifecycle test

```bash
# POST -> 201
curl -i -X POST localhost:8000/users \
  -H 'Content-Type: application/json' \
  -d '{"email": "intern@tech.com", "age": 24}'

# POST same email -> 409 Conflict
curl -i -X POST localhost:8000/users \
  -H 'Content-Type: application/json' \
  -d '{"email": "intern@tech.com", "age": 24}'

# GET -> 200
curl localhost:8000/users

# DELETE -> 204
curl -i -X DELETE localhost:8000/users/1
```
