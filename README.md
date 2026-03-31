# TaskFlow

A minimal task management system with JWT authentication, built with Flask + React + SQLite.

---

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+

### Backend

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Server runs at **http://localhost:5000**

> **Default admin account** created automatically on first run:
> - Email: `admin@taskflow.com`
> - Password: `admin123`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App runs at **http://localhost:5173**

---

## Running Tests

```bash
cd backend
pytest tests/ -v
```

---

## Project Structure

```
taskflow/
├── backend/
│   ├── app/
│   │   ├── api/          # HTTP routes only (auth.py, tasks.py)
│   │   ├── services/     # Business logic (auth_service.py, task_service.py)
│   │   ├── models/       # SQLAlchemy models (user.py, task.py)
│   │   ├── schemas/      # Pydantic validation schemas
│   │   └── database.py   # SQLite engine config
│   ├── tests/            # pytest unit tests
│   ├── app.py            # Entry point
│   └── requirements.txt
└── frontend/
    └── src/
        ├── components/   # Login, Dashboard, Header, TaskForm, TaskList
        ├── services/     # Typed API clients (auth.ts, tasks.ts)
        ├── contexts/     # AuthContext (JWT state)
        └── types/        # TypeScript interfaces
```

---

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/login` | — | Login, returns JWT |
| GET | `/api/auth/me` | ✓ | Get current user |
| POST | `/api/auth/logout` | ✓ | Logout |
| GET | `/api/tasks` | ✓ | List tasks (filter/sort via query params) |
| POST | `/api/tasks` | ✓ | Create task |
| GET | `/api/tasks/<id>` | ✓ | Get task |
| PUT | `/api/tasks/<id>` | ✓ | Update task |
| DELETE | `/api/tasks/<id>` | ✓ | Delete task |
| POST | `/api/tasks/archive/completed` | ✓ | Bulk archive completed |

---

## Key Technical Decisions

### 1. Strict 3-Layer Architecture
API routes → Service layer → Models. Business logic lives exclusively in services; routes handle HTTP only. This keeps each layer independently testable and maintainable.

### 2. JWT Authentication (stateless)
No server-side sessions. Tokens are signed with a secret, expire in 24 hours, and included in an `Authorization: Bearer` header. The frontend stores the token in `localStorage`.

### 3. SQLite with SQLAlchemy ORM
No raw SQL. All queries go through SQLAlchemy to prevent SQL injection and ensure portability. Foreign keys explicitly enabled via `PRAGMA foreign_keys=ON`. Migrating to PostgreSQL requires only changing the `DATABASE_URL`.

### 4. User-Scoped Data Isolation
Every task query filters by `user_id`. Users can never read or modify another user's tasks — enforced at the service layer, not just the API.

### 5. Password Hashing (bcrypt, 12 rounds)
Passwords are never stored in plaintext. bcrypt with 12 rounds provides strong protection against brute-force attacks on the stored hash.

### 6. Pydantic v2 Schema Validation
All API inputs are validated with Pydantic before reaching the service layer. `Field()` constraints (min/max length, numeric bounds) and custom `@field_validator` methods reject bad data early and return structured 400 errors.

### 7. TypeScript `import type` (verbatimModuleSyntax)
The Vite/TypeScript setup uses `verbatimModuleSyntax`, requiring `import type` for all interface/type-only imports. This ensures esbuild correctly strips type declarations and prevents runtime module resolution errors.

### 8. Auto-Admin Seeding
The admin user is created at app startup if not present — no manual DB setup needed. Designed for single-user or small-team use where bootstrapping is a one-time concern.

---

## Environment Variables

### Backend
| Variable | Default | Description |
|----------|---------|-------------|
| `JWT_SECRET` | `taskflow-secret-key-change-in-prod` | JWT signing secret |
| `SECRET_KEY` | `taskflow-dev-secret` | Flask session secret |
| `CORS_ORIGIN` | `http://localhost:5173` | Allowed frontend origin |

### Frontend
| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_URL` | `http://localhost:5000` | Backend API base URL |

Set in `frontend/.env`.
