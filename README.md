# FlyRank Auth API

Week 2 / Assignment A4, Python lane. A small REST API where users can sign up, log in and log out, and where some routes only open if you send a valid token. Built with FastAPI and Supabase Auth.

No passwords are stored in this project and nothing is hashed by hand. Supabase does all of that. This server does the backend half: take a token, check it with Supabase, and either open the door or refuse.

## How the auth flow works

1. The client sends email + password, and this API forwards them to Supabase.
2. Supabase checks them and returns a signed JWT (the access token).
3. The client calls a protected route with `Authorization: Bearer <token>`.
4. This server asks Supabase whether that token is real. If yes, the route runs.

The check itself lives in one place, `app/core/security.py`, as a FastAPI dependency. Protected routes just declare it, so there's no copy-pasted token logic sitting in every route waiting to go out of sync.

## Setup

You need Python 3.10+ and a free Supabase project (no card required).

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env           # Windows: copy .env.example .env
```

Then go to your Supabase dashboard, **Project Settings > API**, and put these into `.env`:

| Variable | Where to get it |
|---|---|
| `SUPABASE_URL` | Project Settings > API > Project URL |
| `SUPABASE_KEY` | Project Settings > API > the **anon / public** key. Not the `service_role` key, that one skips all security. |
| `PORT` | Whatever you want. Defaults to 8000. |

One setting worth changing while you're in the dashboard: under **Authentication > Sign In / Providers > Email**, turn **Confirm email off**. Otherwise a new signup can't log in until they click a link in their inbox. (You'd leave it on in a real app.)

`.env` is in `.gitignore` and was never committed. `.env.example` has the variable names with placeholder values.

## Running it

```bash
uvicorn app.main:app --reload --port 8000
```

You should see `Server running and connected to Supabase`. If a Supabase variable is missing it exits right away and tells you which one.

## API reference

| Method | Route | What it does | Auth | Success | Errors |
|---|---|---|---|---|---|
| POST | `/auth/signup` | Register a new user | no | 201 | 400 if email/password missing or invalid |
| POST | `/auth/login` | Log in, returns the JWT | no | 200 | 400 missing input, 401 wrong credentials |
| POST | `/auth/logout` | End the session | yes | 204 | 401 |
| GET | `/public/info` | Public data | no | 200 | - |
| GET | `/protected/profile` | The user's own profile | yes | 200 | 401 |
| GET | `/protected/dashboard` | Second protected route | yes | 200 | 401 |

Protected routes need the header `Authorization: Bearer <token>`.

Errors all come back the same way:

```json
{ "error": "Access token required" }
```

## Testing with curl

```bash
# sign up -> 201
curl -i -X POST http://localhost:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

# no password -> 400
curl -i -X POST http://localhost:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com"}'

# log in -> 200 with access_token and refresh_token
curl -i -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

# public route -> 200
curl -i http://localhost:8000/public/info

# protected route with no token -> 401 "Access token required"
curl -i http://localhost:8000/protected/profile

# protected route with a real token -> 200
curl -i http://localhost:8000/protected/profile \
  -H "Authorization: Bearer <PASTE_YOUR_ACCESS_TOKEN_HERE>"

# change one character of the token -> 401 "Invalid or expired token"
curl -i http://localhost:8000/protected/profile \
  -H "Authorization: Bearer <TAMPERED_TOKEN>"

# the second protected route, same guard -> 200
curl -i http://localhost:8000/protected/dashboard \
  -H "Authorization: Bearer <PASTE_YOUR_ACCESS_TOKEN_HERE>"

# log out -> 204
curl -i -X POST http://localhost:8000/auth/logout \
  -H "Authorization: Bearer <PASTE_YOUR_ACCESS_TOKEN_HERE>"
```

## Swagger UI

FastAPI generates the docs at <http://localhost:8000/docs>.

The protected routes have a lock icon next to them. To use them in the browser: run `POST /auth/login`, copy the `access_token`, hit **Authorize** at the top right, paste it in, then **Try it out** on `/protected/profile`.

<!-- put your own screenshot at docs/swagger.png -->
![Swagger UI showing the Authorize button and the locked routes](docs/swagger.png)

## A few notes on the security side

- The `service_role` key never goes in this project. It bypasses row level security completely, so only the anon key belongs here.
- `.env` is git-ignored and was never committed. People run bots that scrape keys out of fresh GitHub pushes, so this matters more than it sounds.
- Login returns the same 401 for a wrong password and for an email that doesn't exist. If the messages were different you could use the endpoint to find out who has an account.
- Tokens are checked with `supabase.auth.get_user(token)`, which is a network call to Supabase, not local decoding. Decoding a JWT without verifying the signature would mean anyone could just write their own.
- Only `id`, `email` and `created_at` come back from the profile route. The token is never echoed back, and unhandled errors return a plain 500 with no stack trace.
- Logout kills the refresh token immediately, but the access token is stateless and stays valid until it expires. That surprised me a bit. It's the tradeoff JWTs make, and it's why access tokens are short-lived in the first place.

## Project structure

```
app/
  main.py                  app setup, error handlers, startup check
  core/
    config.py              reads .env, exits early if something's missing
    supabase_client.py     one shared Supabase client
    security.py            the guard, reused by every protected route
  routers/
    auth.py                signup, login, logout
    public.py              /public/info
    protected.py           /protected/profile, /protected/dashboard
  schemas/
    auth.py                pydantic models for requests and responses
.env.example
.gitignore
requirements.txt
setup_git.sh               makes the six stage commits
README.md
```

## AI vs me

<!--
  Stage 7 is optional. The point is writing the prompt yourself from memory,
  so this part is left for you. Replace this with:

  1. The prompt you wrote, word for word.
  2. Whether the AI version ran, and whether it passed the stage 3 and stage 4
     checkpoints (good token -> 200, tampered token -> 401).
  3. Three real differences after `git diff --no-index app/ ai-version/app/`:
     - did it parse the "Bearer " prefix properly, or would a bare
       "Authorization: <token>" crash it or slip through?
     - does it actually check the error from get_user, or trust the result?
       does it log the token anywhere, or reach for the service_role key?
     - what your prompt forgot to say, and what the AI decided on its own.

  Keep the AI's code in its own ai-version/ folder. Your stage 0-6 code is what
  gets submitted.
-->

Skipped for this submission — this stage is optional, and the exercise only works if the prompt is written from memory rather than generated, so it's left undone rather than faked.
