# Auth - Login & Protect

A small FastAPI API that demonstrates how to secure a backend with
[Supabase](https://supabase.com) as the Identity Provider: user sign up /
log in / log out, JWT (bearer token) verification, and route protection via
a reusable FastAPI dependency. Interactive API docs are served with
Swagger UI at `/docs`.

## How it works

1. The client sends `email`/`password` to `POST /auth/signup` or
   `POST /auth/login`. This API forwards those credentials to Supabase Auth
   - it never handles password hashing itself.
2. Supabase validates the credentials and returns a JWT **access token**
   (plus a refresh token).
3. The client sends that token back on later requests in the
   `Authorization: Bearer <token>` header.
4. Protected routes depend on `get_current_user` (see
   [app/dependencies.py](app/dependencies.py)), which extracts the token
   and calls `supabase.auth.get_user(token)` to verify it with Supabase
   before the route handler ever runs.

## Tech stack

- Python 3.10+ / FastAPI
- [`supabase`](https://pypi.org/project/supabase/) (Python SDK) for Supabase Auth
- `python-dotenv` for environment variables
- Built-in Swagger UI at `/docs` (FastAPI's `HTTPBearer` security scheme)

## Setup

### 1. Create a Supabase project

1. Sign up at [supabase.com](https://supabase.com) and create a new project.
2. Go to **Project Settings -> API** and copy the **Project URL** and the
   **anon public** key.
3. (Optional, for quicker manual testing) Go to **Authentication ->
   Providers -> Email** and turn off "Confirm email" so newly signed-up
   users can log in immediately without clicking a confirmation link.

### 2. Configure environment variables

Copy the example file and fill in your own values:

```bash
cp .env.example .env
```

```dotenv
SUPABASE_URL=your_project_url
SUPABASE_KEY=your_anon_key
PORT=3000
```

`.env` is listed in `.gitignore` and is never committed - only
`.env.example` (with placeholder values) is tracked in this repo.

### 3. Install dependencies

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Run the server

```bash
uvicorn app.main:app --reload --port 3000
```

You should see `Server running and connected to Supabase` in the terminal,
with no errors. Swagger UI is now available at
**http://localhost:3000/docs**.

## API reference

| Method | Route                | Auth required?             | Purpose                              |
|--------|-----------------------|-----------------------------|---------------------------------------|
| POST   | `/auth/signup`        | No                          | Create a new user account             |
| POST   | `/auth/login`         | No                          | Authenticate user, return JWT         |
| POST   | `/auth/logout`        | Yes (`Bearer <token>`)      | Terminate the user session            |
| GET    | `/protected/profile`  | Yes (`Bearer <token>`)      | Read the caller's private profile     |
| GET    | `/protected/dashboard`| Yes (`Bearer <token>`)      | Second example of a protected route   |
| GET    | `/public/info`        | No                          | Public, unprotected data              |

### Status codes

| Code | When |
|------|------|
| 200  | Successful login / read |
| 201  | Successful signup |
| 204  | Successful logout (no content) |
| 400  | Missing `email`/`password` in the request body |
| 401  | Missing, malformed, invalid, or expired bearer token; or wrong login credentials |

### Example requests

```bash
# Sign up
curl -i -X POST http://localhost:3000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com", "password":"password123"}'

# Log in
curl -i -X POST http://localhost:3000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com", "password":"password123"}'

# Read profile (replace <TOKEN> with the access_token from /auth/login)
curl -i http://localhost:3000/protected/profile \
  -H "Authorization: Bearer <TOKEN>"

# Log out
curl -i -X POST http://localhost:3000/auth/logout \
  -H "Authorization: Bearer <TOKEN>"

# Public info, no auth needed
curl -i http://localhost:3000/public/info
```

## Swagger UI

`/docs` is fully interactive: protected routes show a padlock icon, and the
"Authorize" button lets you paste a bearer token once and use "Try it out"
on every protected route without re-entering it.

![Swagger UI screenshot](docs/swagger-ui.png)

## Project structure

```
app/
  main.py            FastAPI app, router wiring, shared error handler
  config.py           Loads .env, creates the Supabase client
  schemas.py          Pydantic request bodies
  dependencies.py      Reusable get_current_user auth dependency (HTTPBearer)
  routers/
    auth.py           /auth/signup, /auth/login, /auth/logout
    protected.py        /protected/profile, /protected/dashboard
    public.py           /public/info
```
