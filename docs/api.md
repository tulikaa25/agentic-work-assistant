# API reference (made-up sample)

All endpoints accept and return JSON.

## Authentication

Every request needs the header `Authorization: Bearer <token>`. A missing or expired token returns status 401. Tokens expire after 24 hours; get a new one from `POST /login`.

## Tasks endpoints

`GET /tasks` lists the tasks. `POST /tasks` creates one and needs a `title`; `due` is optional. `PATCH /tasks/{id}` changes the status.

## Rate limits

Each user can send 60 requests per minute. Above that the API returns status 429 with a `Retry-After` header that says how many seconds to wait.
