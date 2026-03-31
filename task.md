# TaskFlow - Project Roadmap

This roadmap follows the guidelines in `agent.md` and requirements in `project.md`.

## Phase 1: Backend Foundation (SQLite + Flask)
- [ ] **Infrastructure Setup**
    - [ ] Initialize Flask factory with 3-layer architecture (`app.py`)
    - [ ] Configure SQLAlchemy for SQLite (FK ON, thread check OFF)
    - [ ] Implement robust error handling middleware
- [ ] **Data Models & Migration**
    - [ ] `User` model with secure password hashing (bcrypt)
    - [ ] `Task` model with `user_id` FK and proper indexes
    - [ ] Create `seed.py` for auto-admin creation (`admin@taskflow.com`)

## Phase 2: Core API & Business Logic
- [ ] **Authentication Layer**
    - [ ] Pydantic Schemas for Login/Register
    - [ ] `AuthService` for JWT session management
    - [ ] Auth API endpoints (`login`, `me`, `logout`)
- [ ] **Task Service Layer**
    - [ ] Pydantic Schemas with validation (`Field` constraints)
    - [ ] `TaskService` with strict data isolation (query by `user_id`)
    - [ ] Business logic for bulk archive and priority sorting
- [ ] **Task API Layer**
    - [ ] Protected CRUD endpoints for tasks
    - [ ] All inputs validated via `Schema Layer`

## Phase 3: Frontend Initialization (React + TS)
- [ ] **Sleek Dark UI Foundation**
    - [ ] Set up Vite/React (Strict Mode)
    - [ ] Define design tokens (Black background #000, white text)
    - [ ] Centralized AuthContext for JWT state
- [ ] **Service Layer**
    - [ ] Typed API services for Auth and Tasks
    - [ ] Base URL environment variable configuration

## Phase 4: Main Components & Flow
- [ ] **Authentication Flow**
    - [ ] Minimal Login Page UI centered with dark card
    - [ ] Protected route wrapper
- [ ] **User Dashboard**
    - [ ] Header with user info and logout
    - [ ] Dashboard layout with Task List integration
- [ ] **Task Operations**
    - [ ] Task Card component with status/priority badges
    - [ ] Collapsible Creation/Edit form
    - [ ] Filter/Sort controls for tasks

## Phase 5: Testing & Observability
- [ ] **Backend Verification**
    - [ ] Unit tests for `AuthService` and `TaskService` (>80% coverage)
    - [ ] Integration tests for critical API paths (100% coverage)
- [ ] **Logging & Security**
    - [ ] Module-level logging for all CRUD operations
    - [ ] Security audit: CORS check, Token expiration (24h)

## Phase 6: Final Polish
- [ ] Add subtle hover micro-animations
- [ ] Final code review (Code Review Checklist in `agent.md`)
