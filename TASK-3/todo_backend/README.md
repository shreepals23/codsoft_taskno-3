# To-Do List Backend (FastAPI)

## Run
    pip install -r requirements.txt
    uvicorn main:app --reload

Swagger docs: http://127.0.0.1:8000/docs (register, click Authorize, then try the APIs)

Default database is SQLite. For MySQL, create `todo_db` and set
`DATABASE_URL=mysql+pymysql://user:password@localhost/todo_db`.
Set `SECRET_KEY` before deploying.

## Endpoints
| Method | URL | Use |
|---|---|---|
| POST | /auth/register, /auth/login | Sign up, get JWT |
| POST | /tasks | Add task |
| GET | /tasks?completed=&search=&priority=&category= | List, search, filter |
| GET / PUT / DELETE | /tasks/{id} | View, update, delete |
| PATCH | /tasks/{id}/status | Mark completed or pending |
