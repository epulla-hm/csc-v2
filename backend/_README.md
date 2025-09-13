# Rules API - FastAPI with SQLAlchemy

A simple REST API for managing rules with linked list structure using FastAPI, SQLAlchemy, and Alembic.

## Features

- **CRUD operations** for rules
- **Linked list structure** (parent-child relationships)
- **Soft delete** functionality
- **Timestamp tracking** (created_at, updated_at, disabled_at)
- **Automatic API documentation** with Swagger UI
- **Database migrations** with Alembic

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run database migrations:
   ```bash
   alembic upgrade head
   ```

3. Start the API server:
   ```bash
   uvicorn src.app:app --reload
   ```

4. Access the API:
   - **API Documentation**: http://localhost:8000/docs
   - **Alternative docs**: http://localhost:8000/redoc
   - **Root endpoint**: http://localhost:8000/

## API Endpoints

### Rules

- `POST /rules/` - Create a new rule
- `GET /rules/` - Get all rules (with filtering options)
- `GET /rules/{id}` - Get a specific rule
- `PUT /rules/{id}` - Update a rule
- `DELETE /rules/{id}` - Delete a rule

### Query Parameters

- `skip` - Number of records to skip (pagination)
- `limit` - Number of records to return (max 1000)
- `active_only` - Return only active rules (not soft deleted)
- `parent_rule_id` - Filter by parent rule ID
- `soft_delete` - Perform soft delete instead of hard delete

## Database Schema

```python
class Rule(Base):
    __tablename__ = 'rule'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, index=True)
    rule = Column(String)  
    state = Column(String)
    parent_rule_id = Column(Integer, ForeignKey('rule.id'), nullable=True, index=True)
    created_at = Column(DateTime, server_default=func.now(), index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    disabled_at = Column(DateTime, nullable=True)
```

### Indexes

- Individual indexes on: `name`, `parent_rule_id`, `created_at`
- Composite index on: `(name, parent_rule_id, created_at)`

## Example Usage

### Create a rule
```bash
curl -X POST "http://localhost:8000/rules/" \
  -H "Content-Type: application/json" \
  -d '{"name": "Root Rule", "rule": "Base rule", "state": "active"}'
```

### Get all rules
```bash
curl "http://localhost:8000/rules/"
```

### Get child rules
```bash
curl "http://localhost:8000/rules/?parent_rule_id=1"
```

### Soft delete a rule
```bash
curl -X DELETE "http://localhost:8000/rules/1?soft_delete=true"
```

## Database Migrations

### Creating a new migration

To auto-generate a migration based on model changes:
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Applying migrations

Apply all pending migrations:
```bash
alembic upgrade head
```

### Rolling back migrations

Downgrade to previous revision:
```bash
alembic downgrade -1
```

### Viewing migration history

Show current revision:
```bash
alembic current
```

Show migration history:
```bash
alembic history
```

To reset db from scratch (development only):
```bash
rm database.db
alembic upgrade head
```

## Development

The project structure:
```
src/
├── api/
│   ├── __init__.py
│   ├── dependencies.py
│   └── routes.py
├── db/
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   └── models.py
├── app.py
├── crud.py
├── main.py
└── schemas.py
```

## Configuration

- **Database URL**: `sqlite:///database.db` (configured in `alembic.ini`)
- **API Host**: `localhost:8000` (default uvicorn settings)
- **CORS**: Enabled for all origins (development only)


# TODOs
- [ ] Create new tables for state, states_order
- [ ] Create a retrocompatible way to load yaml rules to sqlite rules
- [ ] Create `/csc/check?ids=1,2,3` GET endpoint
   - [ ] Create LOS MySQL connector
   - [ ] Add mixin files from original CSC code (functions.py, app.py, los.py)
   - [ ] Create a new table for persistence layer (TBD)
- [ ] Create a way to load csv rules (TBD)