# TaskFlow - Task Management System

## Project Overview

**TaskFlow** is a clean, minimal task management system with authentication, allowing users to manage their tasks in a distraction-free environment. Built with Flask backend, React frontend, SQLite database, and a sleek black theme.

**Stack:**
- Backend: Flask (Python) with SQLAlchemy ORM, JWT authentication
- Frontend: React (TypeScript), minimal dark UI
- Database: SQLite
- Validation: Pydantic (backend), TypeScript (frontend)
- UI Theme: Black background, white text, minimal design

---

## Core Features

### Authentication
- **Auto-created Admin:** Admin user created automatically on first run
  - Email: admin@taskflow.com
  - Password: admin123 (change on first login)
- **Login Page:** Public page for user authentication
- **JWT Tokens:** Secure session management
- **Protected Dashboard:** Task management accessible only after login

### Task Management (User Dashboard)
- Create tasks with title, description, priority (1-5), and optional due date
- Read all tasks belonging to logged-in user
- Update any task field (title, description, status, priority, due date)
- Delete tasks permanently
- Filter tasks by status (pending, in_progress, completed, archived)
- Sort tasks by priority (highest first) or creation date

### Task Status Flow
- **Pending** → In Progress → Completed → Archived
- Users can move tasks through statuses
- Bulk archive all completed tasks

### User-Specific Data
- Each user sees only their own tasks
- No cross-user data access
- Admin user has same functionality (personal tasks)

---

## Architecture

### Backend Structure
```
backend/
├── app/
│ ├── api/
│ │ ├── auth.py # Login, register, me endpoints
│ │ └── tasks.py # Task CRUD endpoints (protected)
│ ├── services/
│ │ ├── auth_service.py # Login, token validation
│ │ └── task_service.py # Task business logic
│ ├── models/
│ │ ├── user.py # User model with password hashing
│ │ └── task.py # Task model with user_id FK
│ ├── schemas/
│ │ ├── auth.py # Login, register schemas
│ │ └── task.py # Task validation schemas
│ └── database.py # SQLite connection
├── seed.py # Auto-create admin user
├── tests/ # Unit/integration tests
└── app.py # Flask factory
```

### Frontend Structure
```
frontend/
├── src/
│ ├── components/
│ │ ├── Login.tsx # Login page
│ │ ├── Dashboard.tsx # Task management UI
│ │ ├── TaskList.tsx # Display tasks
│ │ ├── TaskForm.tsx # Create/edit tasks
│ │ └── Header.tsx # Logout button, user info
│ ├── services/
│ │ ├── auth.ts # Login, logout, token handling
│ │ └── tasks.ts # Task API calls
│ ├── contexts/
│ │ └── AuthContext.tsx # Auth state management
│ └── types/
│ ├── auth.ts # User, login types
│ └── task.ts # Task types
```

### Database Schema

**Users Table (users):**
- id: INTEGER, PRIMARY KEY, AUTOINCREMENT
- email: VARCHAR(120), UNIQUE, NOT NULL
- password_hash: VARCHAR(128), NOT NULL
- role: VARCHAR(20), DEFAULT 'user'
- created_at: DATETIME, NOT NULL

**Tasks Table (tasks):**
- id: INTEGER, PRIMARY KEY, AUTOINCREMENT
- user_id: INTEGER, FOREIGN KEY → users.id, NOT NULL
- title: VARCHAR(200), NOT NULL
- description: TEXT
- status: VARCHAR(20), NOT NULL, DEFAULT 'pending'
- priority: INTEGER, NOT NULL, DEFAULT 1
- due_date: DATETIME
- created_at: DATETIME, NOT NULL
- updated_at: DATETIME, NOT NULL

**Indexes:**
- idx_tasks_user_id ON tasks(user_id)
- idx_tasks_status ON tasks(status)
- idx_tasks_priority ON tasks(priority)

---

## UI Design (Black/Minimal Theme)

### Color Palette
- **Background:** Black (#000000)
- **Cards:** Dark gray (#111111)
- **Text:** White (#ffffff) / Light gray (#9ca3af)
- **Borders:** Dark gray (#1f2937)
- **Accent:** Subtle blue (#3b82f6)

### Layout
- Clean login page centered on screen
- Dashboard: Header with user info/logout, main task area
- Cards for each task with status badges
- Minimal form inputs with dark backgrounds
- Subtle hover effects on interactive elements

---

## Key Technical Decisions

### 1. JWT Authentication
**Decision:** JSON Web Tokens for stateless authentication  
**Why:** No server-side session storage, scales horizontally, works with React  
**Tradeoff:** Tokens need expiration handling on frontend

### 2. Auto-Admin Creation
**Decision:** Seed admin user on first database initialization  
**Why:** Ensures at least one admin exists without manual DB setup  
**Tradeoff:** Default password should be changed on first login

### 3. User-Specific Tasks
**Decision:** Each task belongs to a user via foreign key  
**Why:** Data isolation, each user sees only their tasks  
**Tradeoff:** Additional query filter, but ensures privacy

### 4. Password Hashing (bcrypt)
**Decision:** Hash passwords with bcrypt before storing  
**Why:** Security best practice, prevents plaintext password storage  
**Tradeoff:** Slightly slower login, but worth for security

### 5. Dark Theme
**Decision:** Black background, white text, minimal design  
**Why:** Easy on eyes, modern aesthetic, reduces eye strain  
**Tradeoff:** Less traditional, but aligns with current trends

---

## Authentication Flow

1. **First Run:** Admin user created automatically
2. **User visits:** Login page
3. **Enters credentials:** Email + password
4. **Backend validates:** Checks credentials, returns JWT
5. **Frontend stores:** JWT in localStorage or httpOnly cookie
6. **Dashboard access:** Includes JWT in Authorization header
7. **Logout:** Clear token, redirect to login

---

## API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/auth/login` | Email/password login | Public |
| GET | `/api/auth/me` | Get current user | Required |
| POST | `/api/auth/logout` | Logout (client-side token clear) | Required |
| GET | `/api/tasks` | Get user's tasks | Required |
| POST | `/api/tasks` | Create task | Required |
| GET | `/api/tasks/<id>` | Get specific task | Required |
| PUT | `/api/tasks/<id>` | Update task | Required |
| DELETE | `/api/tasks/<id>` | Delete task | Required |
| POST | `/api/tasks/archive/completed` | Archive completed tasks | Required |

---

## Testing Strategy

### Backend Tests
- Test user creation (admin seeding)
- Test login with valid/invalid credentials
- Test protected routes with/without JWT
- Test task CRUD operations per user
- Test data isolation (user A cannot access user B's tasks)

### Frontend Tests
- Test login flow
- Test protected route redirects
- Test task creation/deletion UI

---

## Observability

### Logging
- INFO: User login, task creation
- WARNING: Failed login attempts, unauthorized access attempts
- ERROR: Database errors, token validation failures

### Security
- Passwords hashed with bcrypt (12 rounds)
- JWT expiration: 24 hours
- CORS restricted to frontend origin

---

## Tradeoffs & Limitations

### SQLite Limitations
- Single writer, fine for single user or small team
- **Mitigation:** SQLAlchemy makes PostgreSQL migration easy

### Token Storage
- localStorage (vulnerable to XSS) vs httpOnly cookie (CSRF risk)
- **Decision:** httpOnly cookie for production, localStorage for simplicity in development

---

## Extension Paths
- **Short-term:** Password reset, email notifications
- **Medium-term:** Team workspaces, file attachments
- **Long-term:** PostgreSQL migration, mobile app

---

## Project Size
- Backend: ~500 lines
- Frontend: ~500 lines
- Tests: ~200 lines
- **Total: ~1200 lines**

---

## Summary

TaskFlow is a complete, secure task management system featuring an auto-created admin, JWT-based login, and a clean minimalist dark theme.
