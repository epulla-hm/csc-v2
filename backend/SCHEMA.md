# Database Schema Documentation

This document describes the database schema for the Rules API system, including entity relationships and field specifications.

## Entity Relationship Diagram

```mermaid
erDiagram
    Rule {
        int id PK
        string name
        string rule
        string state
        string only
        string ignore
        string when
        string debug
        int parent_rule_id FK
        datetime created_at
        datetime updated_at
        datetime disabled_at
    }

    State {
        int id PK
        string name UK "unique"
        string description
        datetime created_at
        datetime updated_at
        datetime disabled_at
    }

    StatesOrder {
        int id PK
        string order "semicolon-separated state IDs"
        datetime created_at
        datetime updated_at
    }

    LpApp {
        int id PK
        int los_id UK "unique"
        string application_id
        string payoff_uid
        int lms_id
        string crb_id
        datetime created_at
        datetime updated_at
    }

    CscHistoryResult {
        int id PK
        int lp_app_id FK
        string results "JSON string"
        enum trigger_type "by_los_id | by_origination_date"
        datetime created_at
    }

    Rule ||--o{ Rule : "parent-child (self-referential)"
    LpApp ||--o{ CscHistoryResult : "has many CSC results"
```

## Entity Descriptions

### Rule
**Purpose**: Stores business rules with hierarchical linked-list structure for decision-making logic.

**Key Features**:
- Self-referential relationship for parent-child hierarchy
- Soft delete capability via `disabled_at` timestamp
- Support for conditional logic with `only`, `ignore`, and `when` fields
- Debug mode support for rule evaluation

**Relationships**:
- Self-referential: A rule can have a parent rule and multiple child rules
- Each rule can be part of a tree/linked-list structure

### State
**Purpose**: Defines application workflow states (e.g., approved, declined, pending, review).

**Key Features**:
- Unique state names to prevent duplicates
- Descriptive text for each state
- Soft delete capability for historical data preservation

**Relationships**:
- Referenced by StatesOrder for workflow configuration
- Used by business rules for state transitions

### StatesOrder
**Purpose**: Maintains the sequence/order of states in the application workflow.

**Key Features**:
- Single configuration record (typically one row)
- Stores state order as semicolon-separated string of state IDs
- Allows dynamic reordering of workflow states

**Relationships**:
- Logically references State entities through the order field

### LpApp (Loan Program Application)
**Purpose**: Central application record linking various system identifiers.

**Key Features**:
- Unique LOS (Loan Origination System) ID as primary business key
- Links to multiple external systems (LMS, CRB)
- Application and payoff tracking

**Relationships**:
- One-to-many with CscHistoryResult for tracking evaluation history

### CscHistoryResult (Credit Scoring Check History Result)
**Purpose**: Stores results and history of credit scoring evaluations.

**Key Features**:
- JSON-formatted results storage for flexible data structure
- Trigger type tracking (manual vs. automated evaluation)
- Immutable history record (no updates, only inserts)

**Relationships**:
- Many-to-one with LpApp (multiple evaluations per application)

## Field Specifications

### Common Patterns
- **Primary Keys**: Auto-incrementing integers (`id`)
- **Timestamps**: `created_at`, `updated_at` with automatic management
- **Soft Deletes**: `disabled_at` timestamp (NULL = active, timestamp = deleted)
- **Indexes**: Applied to foreign keys, frequently queried fields, and timestamp columns

### Trigger Types (Enum)
```python
class TriggerType(enum.Enum):
    by_los_id = "by_los_id"
    by_origination_date = "by_origination_date"
```

## Database Constraints

### Unique Constraints
- `State.name` - Ensures no duplicate state names
- `LpApp.los_id` - Ensures one record per LOS application

### Foreign Key Relationships
- `Rule.parent_rule_id` → `Rule.id` (self-referential)
- `CscHistoryResult.lp_app_id` → `LpApp.id`

### Indexes
- Primary keys (automatic)
- Foreign key columns for join performance
- `created_at` timestamps for chronological queries
- Frequently filtered columns (`name`, `state`, etc.)

## Data Flow

1. **Application Creation**: New applications create `LpApp` records
2. **Rule Evaluation**: Business rules from `Rule` table are applied
3. **State Management**: Applications move through `State` workflow
4. **CSC Processing**: Evaluations create `CscHistoryResult` records
5. **Workflow Order**: `StatesOrder` defines the sequence of states

## Migration Strategy

The database uses Alembic for version control and migrations:
- Schema changes are tracked in version files
- Automatic migration generation from model changes
- Forward and backward migration support
- Index management for performance optimization