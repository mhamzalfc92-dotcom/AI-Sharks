# Gym Management API

Production-ready backend for a Gym Management Application built with FastAPI, PostgreSQL, SQLAlchemy, and JWT authentication.

## Features

- **Authentication**: Registration, login, JWT tokens, refresh tokens, logout
- **Roles**: Admin, Trainer, Member with role-based access control
- **Attendance**: Check-in, manual marking, date range filtering, monthly reports
- **Workout Tips**: Create, read, update, delete; category filtering; visibility (all/trainer-specific)
- **API Docs**: Swagger UI at `/docs`, ReDoc at `/redoc`

## Tech Stack

- Python 3.11+
- FastAPI
- PostgreSQL
- SQLAlchemy 2.0
- Alembic
- Pydantic
- Passlib (bcrypt)
- python-jose (JWT)

## Project Structure

```
app/
  main.py              # FastAPI app entry
  core/
    config.py          # Settings from env
    security.py        # JWT, password hashing
    exceptions.py      # Custom exceptions
  models/              # SQLAlchemy models
  schemas/             # Pydantic schemas
  services/            # Business logic
  api/
    deps.py            # Dependencies (auth, roles)
    routers/           # API routes
  db/
    session.py         # DB session
alembic/               # Migrations
scripts/
  seed_admin.py        # Seed admin user
```

## Setup

### 1. Clone and install dependencies

```bash
cd gym-management-api
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Environment

```bash
cp .env.example .env
# Edit .env with your DATABASE_URL and JWT_SECRET_KEY
```

### 3. Database

```bash
# Create database (PostgreSQL)
createdb gym_db

# Run migrations
alembic upgrade head
```

### 4. Seed admin user

```bash
python scripts/seed_admin.py
# Default: admin@gym.com / Admin123!
```

### 5. Run

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Docker

```bash
# Build and run
docker-compose up -d

# Run migrations
docker-compose exec api alembic upgrade head

# Seed admin
docker-compose exec api python scripts/seed_admin.py
```

## API Endpoints

### Auth
- `POST /api/v1/auth/register` - Register member
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/refresh` - Refresh token
- `POST /api/v1/auth/logout` - Logout
- `GET /api/v1/auth/me` - Current user (protected)

### Users (protected)
- `GET /api/v1/users` - List users (admin)
- `POST /api/v1/users` - Create user (admin)
- `GET /api/v1/users/{id}` - Get user
- `PATCH /api/v1/users/{id}` - Update user
- `GET /api/v1/users/assigned-members` - Assigned members (trainer)

### Attendance (protected)
- `POST /api/v1/attendance` - Mark attendance (trainer/admin)
- `POST /api/v1/attendance/check-in` - Member self check-in
- `GET /api/v1/attendance` - List with filters
- `GET /api/v1/attendance/summary` - Monthly summary
- `PATCH /api/v1/attendance/{id}` - Update (check-out)

### Workout Tips (protected)
- `POST /api/v1/workout-tips` - Create (trainer/admin)
- `GET /api/v1/workout-tips` - List (filter by category)
- `GET /api/v1/workout-tips/{id}` - Get
- `PATCH /api/v1/workout-tips/{id}` - Update
- `DELETE /api/v1/workout-tips/{id}` - Delete

## Example cURL Requests

### Register
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"member@test.com","password":"Member123!","full_name":"John Doe"}'
```

### Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@gym.com","password":"Admin123!"}'
```

### Get profile (with token)
```bash
curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer <access_token>"
```

### Member check-in
```bash
curl -X POST http://localhost:8000/api/v1/attendance/check-in \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### Create workout tip
```bash
curl -X POST http://localhost:8000/api/v1/workout-tips \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Warm-up","content":"Always warm up before training","category":"strength","visibility":"all"}'
```

## Example JSON Responses

### Login response
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### User response
```json
{
  "id": 1,
  "email": "admin@gym.com",
  "full_name": "Gym Admin",
  "phone": null,
  "bio": null,
  "is_active": true,
  "role": "admin",
  "role_id": 1,
  "trainer_id": null,
  "created_at": "2025-01-01T00:00:00Z"
}
```

### Paginated list
```json
{
  "items": [...],
  "total": 42,
  "page": 1,
  "page_size": 20,
  "total_pages": 3
}
```

## Frontend (React + Vite)

A frontend for testing the API is included in `frontend/`.

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. The Vite dev server proxies `/api` to the backend, so both must run:

1. **Backend** (port 8000): `uvicorn app.main:app --reload`
2. **Frontend** (port 3000): `cd frontend && npm run dev`

### Test accounts

- **Admin**: Run `python scripts/seed_admin.py` then login with `admin@gym.com` / `Admin123!`
- **Member**: Register via the UI

## License

MIT
