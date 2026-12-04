# Tasks API

Small CRUD service: FastAPI + Pydantic over SQLite.

## Run

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Interactive docs at <http://localhost:8000/docs>.

### Docker

```bash
docker build -t tasks-api .
docker run -p 8000:8000 -v tasks-data:/data tasks-api
```

## API

| Method | Path          | Description                    |
|--------|---------------|--------------------------------|
| GET    | `/health`     | Liveness check                 |
| POST   | `/tasks`      | Create (`title`, `done`)       |
| GET    | `/tasks`      | List all                       |
| GET    | `/tasks/{id}` | Get one                        |
| PATCH  | `/tasks/{id}` | Partial update                 |
| DELETE | `/tasks/{id}` | Delete (204)                   |

```bash
curl -X POST localhost:8000/tasks -H 'content-type: application/json' -d '{"title":"ship it"}'
```

`title` is 1-200 chars (422 otherwise); unknown ids return 404. Schema is in [`schema.sql`](schema.sql),
applied on startup. DB path is set by `DB_PATH` (default `tasks.db`).

## Test

```bash
pip install -r requirements-dev.txt
pytest
```

CI runs the tests on every push to `main` and every pull request.

## Git workflow

Linear history on `main`, one [Conventional Commit](https://www.conventionalcommits.org/) per concern
(`feat`, `test`, `build`, `ci`, `docs`, `chore`).
