# TaskFlow - AI Guidance Rules

## Project Identity
**Project:** TaskFlow - Task Management System  
**Stack:** Flask (Python) + React (TypeScript) + SQLite  
**Architecture:** Strict 3-layer separation (API → Service → Database)

---

## 1. Non-Negotiable Architecture Rules

### Layer Separation
- **API Layer** (`app/api/`): HTTP request/response only. NO business logic, NO direct database access.
- **Service Layer** (`app/services/`): ALL business logic, validation rules, orchestration.
- **Model Layer** (`app/models/`): Database schema definition ONLY. NO business logic.
- **Schema Layer** (`app/schemas/`): Input/output validation with Pydantic.

### Dependency Direction
- API → Service → Model (always inward)
- NEVER import models directly in API routes
- NEVER import schemas in models

---

## 2. SQLite-Specific Constraints

### Required Patterns
- Primary keys MUST use `autoincrement=True`
- ALWAYS enable foreign keys with `PRAGMA foreign_keys=ON`
- Use `connect_args={"check_same_thread": False}` for Flask compatibility
- Use in-memory database for tests: `sqlite:///:memory:`

### Forbidden Patterns
- Raw SQL queries (use SQLAlchemy ORM)
- MySQL/PostgreSQL specific column types
- ALTER TABLE DROP COLUMN (SQLite doesn't support)
- Server-side defaults that SQLite doesn't support

---

## 3. Backend Development Rules

### API Routes (max 30 lines)
- Use Pydantic schemas for validation
- Call service methods for operations
- Return appropriate HTTP status codes
- Handle ValidationError → 400, NotFound → 404, others → 500

### Service Methods
- Contain all business logic
- Use dependency injection for database session
- Raise specific exceptions (ValueError, ValidationError)
- Each method has single responsibility

### Models
- Define schema with SQLAlchemy
- Include `to_dict()` method for serialization
- Define relationships with proper foreign keys
- Add indexes for frequently queried fields

### Schemas (Pydantic)
- Use `Field()` for constraints (min_length, max_length, ge, le)
- Include custom validators with `@validator`
- Use `model_dump()` not `dict()` (Pydantic v2)

---

## 4. Frontend Development Rules

### TypeScript (Strict Mode Required)
- NEVER use `any` type
- Define interfaces for all API responses
- Type all function parameters and returns
- Use `strict: true` in tsconfig.json

### React Components
- Always handle loading states
- Always handle error states
- Use functional components with hooks
- NO business logic in components

### API Service
- Typed methods returning Promises with interfaces
- Handle HTTP errors explicitly
- Base URL from environment variable

---

## 5. Testing Requirements

### Backend Tests (pytest)
- Service methods MUST have unit tests
- Use fixtures for database sessions
- Test success and failure paths
- Test edge cases (null, empty, boundary)
- Test names: `test_[function]_[scenario]`

### Test Coverage Target
- Service layer: >80%
- Critical API paths: 100%

---

## 6. Error Handling Standards

### Backend
```python
# Pattern to follow
try:
    result = service.method()
except ValidationError as e:
    return jsonify({"errors": e.errors()}), 400
except ValueError as e:
    return jsonify({"error": str(e)}), 400
except sqlite3.IntegrityError as e:
    logger.error(f"DB error: {e}")
    return jsonify({"error": "Database constraint violation"}), 409
except Exception as e:
    logger.error(f"Unexpected: {e}", exc_info=True)
    return jsonify({"error": "Internal server error"}), 500
```
### Frontend
- Always catch errors in async operations
- Display user-friendly error messages
- Log errors for debugging (development only)

---

## 7. Logging Requirements
- Use module-level logger: `logger = logging.getLogger(__name__)`
- INFO: Normal operations (create, update, delete)
- WARNING: Validation failures, resource not found
- ERROR: Exceptions, database errors, external service failures
- Include context (IDs, relevant data) in log messages

---

## 8. Prompting AI - Required Format
When requesting code generation, use this exact format:

```markdown
**Layer:** [API/Service/Model/Schema/Frontend]
**File:** [exact file path]
**Purpose:** [brief description]

**Inputs:**
- [param]: [type], [validation]

**Outputs:**
- [return type], [description]

**Business Rules:**
- [rule 1]
- [rule 2]

**Error Cases:**
- [scenario] → [expected behavior]

**SQLite Notes:** [specific considerations]

**Tests Required:**
- [test case 1]
- [test case 2]
```

---

## 9. Code Review Checklist
Before marking code as complete:
- [ ] NO business logic in API routes
- [ ] All inputs validated with Pydantic
- [ ] Functions ≤ 30 lines
- [ ] Type hints on all functions
- [ ] Error handling for all external calls
- [ ] Unit tests for service methods
- [ ] SQLite compatible
- [ ] NO any types in TypeScript
- [ ] Loading/error states in React components
- [ ] Logging appropriate level and context
