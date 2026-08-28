# Project context

FlyRank internship, Backend track, Week 2, Assignment A4: "Auth - Login & protect".
Python lane. FastAPI + Supabase Auth. This is a graded weekly assignment, not a
production service, so keep everything as simple as the spec allows.

## What the assignment requires

Six routes, and these exact status codes:

| Route | Auth | Success | Errors |
|---|---|---|---|
| `POST /auth/signup` | no | 201 | 400 missing/invalid input |
| `POST /auth/login` | no | 200 | 400 missing input, 401 bad credentials |
| `POST /auth/logout` | yes | 204 | 401 |
| `GET /public/info` | no | 200 | - |
| `GET /protected/profile` | yes | 200 | 401 |
| `GET /protected/dashboard` | yes | 200 | 401 |

Other hard requirements:

- Every error response is shaped `{"error": "..."}`, never FastAPI's default `{"detail": ...}`.
- A missing email or password is **400**, not FastAPI's default 422.
- The auth check must be one reusable dependency applied to more than one route,
  not copy-pasted into each route body.
- Swagger at `/docs` must show the padlock on protected routes and the Authorize
  flow must work end to end from the browser.
- Public GitHub repo, 6+ commits with the stage messages, README with an
  endpoint/auth table and a Swagger screenshot.

## Rules that are not up for negotiation

- **Never write password hashing or JWT signing.** Supabase does all of it. The
  server only sends credentials to Supabase and verifies tokens it hands back.
- **Only the anon/public key** goes in this project. The `service_role` key
  bypasses row level security and must never appear in code, `.env`, or docs.
- **`.env` is git-ignored and must never be committed.** `.env.example` holds the
  key names with placeholder values.
- Tokens are verified with `supabase.auth.get_user(token)`, a real network call.
  Never decode a JWT locally without verifying the signature.
- Login returns the same 401 for a wrong password and an unknown email, so the
  endpoint can't be used to find out which emails have accounts.
- Don't add features the assignment doesn't ask for. Rate limiting, refresh
  endpoints and role checks were deliberately removed to keep this to scope.

## Layout

```
app/
  main.py                app setup, JSON error handlers, lifespan startup check
  core/
    config.py            reads .env, exits early if a variable is missing
    supabase_client.py   one shared client, built from the anon key
    security.py          THE GUARD - get_current_user, used by every protected route
  routers/
    auth.py              signup, login, logout
    public.py            /public/info
    protected.py         /protected/profile, /protected/dashboard
  schemas/
    auth.py              pydantic request/response models
setup_git.sh             creates the six stage commits
```

`app/core/security.py` is the important file. It does two things in order:
rejects a missing or malformed `Authorization: Bearer` header with 401
("Access token required"), then asks Supabase whether the token is real and
rejects it with 401 ("Invalid or expired token") if not.

## Environment

- Windows, PowerShell. `.venv` in the project root.
- Run with `python -m uvicorn app.main:app --reload --port 8000` from the folder
  that contains `app/` (not from inside `app/`).
- Use **Git Bash** for curl commands. PowerShell aliases `curl` to
  `Invoke-WebRequest` and mangles quotes inside JSON bodies.
- `requirements.txt` uses minimum versions, not exact pins, because exact old
  pins force a source build of pydantic-core on Python 3.14 and that needs an
  MSVC toolchain. Don't re-pin them.

## Style

Plain, junior-developer Python. Comments explain *why* a line exists, not what it
does, and there aren't many of them. No elaborate type annotations. The README is
written in the student's own voice - keep it that way, don't make it sound like
marketing copy.

## Still to do

- Screenshot of Swagger UI saved to `docs/swagger.png` (README already links it).
- Push to a public GitHub repo via `setup_git.sh`.
- Stage 7 ("AI vs me") is optional. If it's attempted, the prompt must be written
  from memory by the student, the AI's code goes in `ai-version/`, and the README
  section gets filled in with three concrete differences.
