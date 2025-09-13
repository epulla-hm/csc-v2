# Rules API - FastAPI Backend

A comprehensive REST API for managing rules with linked list structure using FastAPI, SQLAlchemy, and Alembic. This API supports credit scoring checks (CSC), loan origination system (LOS) integration, and application management.

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- pip

### Installation

1. Clone the repository and navigate to the backend directory
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up environment variables (see [Environment Variables](#environment-variables))
4. Run database migrations:
   ```bash
   alembic upgrade head
   ```
5. Start the development server:
   ```bash
   uvicorn src.app:app --reload
   ```
6. Access the API:
   - **API Documentation**: http://localhost:8000/docs
   - **Alternative docs**: http://localhost:8000/redoc
   - **Root endpoint**: http://localhost:8000/

## 📁 Project Structure

```
.
├── alembic/                    # Database migrations and versioning
│   └── versions/               # Migration version files
├── src/                        # Source code directory
│   ├── config/                 # Configuration and settings
│   │   ├── holidays/           # Holiday date configurations
│   │   └── los/                # LOS database connection configs
│   ├── controller/             # API route controllers (FastAPI routers)
│   ├── db/                     # Database models and seeding
│   │   └── seed_data/          # Initial/sample data files
│   ├── model/                  # Pydantic schemas for request/response
│   ├── repository/             # Data access layer
│   │   └── los/                # LOS-specific data access objects
│   ├── service/                # Business logic layer
│   └── utils/                  # Utility functions and helpers
├── .env                        # Environment variables
├── Makefile                    # Build and deployment scripts
├── README.md                   # Project documentation
├── SCHEMA.md                   # Database schema documentation
├── _README.md                  # Original reference documentation
├── alembic.ini                 # Alembic configuration
├── database.db                 # SQLite database (auto-generated)
└── requirements.txt            # Python dependencies
```

## 🔧 Environment Variables

Create a `.env` file in the backend directory with the following variables:

```env
# SQLite Database
SQLITE_DB_URL=sqlite:///database.db

# LOS MySQL Database (for external system integration)
LOS_DB_USER=your_los_db_user
LOS_DB_PASSWORD=your_los_db_password
LOS_DB_HOST=your_los_db_host
LOS_DB_PORT=3306
LOS_DB_NAME=your_los_db_name
```

## 📋 Requirements

### Core Dependencies
- **FastAPI** (0.115.6) - Modern web framework
- **SQLAlchemy** (2.0.36) - ORM
- **Alembic** (1.13.3) - Database migrations
- **Pydantic** (2.11.7) - Data validation
- **Uvicorn** (0.32.1) - ASGI server
- **PyMySQL** (1.1.2) - MySQL connector
- **PyYAML** (6.0.2) - YAML processing
- **python-dotenv** (1.1.1) - Environment variables

### Development Dependencies
- **python-multipart** - File upload support
- **python-dateutil** - Date parsing utilities

## 🛠 Tech Stack

- **Framework**: FastAPI
- **Database**: SQLite (primary), MySQL (LOS integration)
- **ORM**: SQLAlchemy 2.0
- **Migrations**: Alembic
- **Validation**: Pydantic
- **Server**: Uvicorn
- **Documentation**: Swagger UI / ReDoc (auto-generated)

## 📡 API Endpoints

### Rules Management (`/rules`)
- `POST /rules/` - Create a new rule
- `GET /rules/` - Get all rules (with filtering options)
- `GET /rules/{id}` - Get a specific rule
- `GET /rules/{id}/path` - Get rule hierarchy path
- `PUT /rules/{id}` - Update a rule
- `DELETE /rules/{id}` - Soft delete a rule
- `PATCH /rules/{id}/restore` - Restore a soft-deleted rule
- `POST /rules/load` - Load rules from YAML/CSV files

### States Management (`/states`)
- `POST /states/` - Create a new state
- `GET /states/` - Get all states
- `GET /states/{id}` - Get a specific state
- `GET /states/order` - Get current state order
- `PUT /states/{id}` - Update a state
- `PUT /states/order` - Update state order
- `DELETE /states/{id}` - Soft delete a state
- `PATCH /states/{id}/restore` - Restore a soft-deleted state

### Credit Scoring Check (`/csc`)
- `POST /csc/by_los_id/{los_id}` - Run CSC evaluation for LOS ID

### LOS Integration (`/los`)
- `GET /los/{los_id}/general_info` - Get LOS application general info
- `GET /los/{los_id}/custom_fields` - Get LOS application custom fields

### Application Management (`/apps`)
- `POST /apps/` - Create a new LP application
- `GET /apps/` - Get all LP applications
- `GET /apps/{id}` - Get a specific LP application
- `GET /apps/{id}/csc_results` - Get CSC results for an application
- `PUT /apps/{id}` - Update an LP application

### Utility Endpoints
- `GET /` - Root endpoint with API info
- `GET /health` - Health check with database status
- `POST /seed` - Seed database with initial data

### Query Parameters

Most endpoints support pagination and filtering:
- `skip` - Number of records to skip (pagination)
- `limit` - Number of records to return (max 1000)
- `active_only` - Return only active records (not soft deleted)
- `parent_rule_id` - Filter rules by parent rule ID

## 🗄 Database Schema

The database consists of the following main entities:

- **Rule** - Business rules with hierarchical linked-list structure supporting parent-child relationships, soft deletes, and rule conditions
- **State** - Application workflow states (e.g., approved, declined, pending) with unique names and descriptions
- **StatesOrder** - Configuration for the order/sequence of states in the workflow (stored as semicolon-separated state IDs)
- **LpApp** - Loan application records linking various system identifiers (LOS ID, LMS ID, CRB ID, etc.)
- **CscHistoryResult** - Credit scoring check results and evaluation history linked to LP applications

For detailed entity relationships, ER diagram, and field specifications, see [SCHEMA.md](SCHEMA.md).

## 🔄 Database Migrations

### Creating a migration
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Applying migrations
```bash
alembic upgrade head
```

### Rolling back
```bash
alembic downgrade -1
```

### View migration status
```bash
alembic current
alembic history
```

### Reset database (development only)
```bash
rm database.db
alembic upgrade head
```

## 🧪 Development

### Starting the server
```bash
uvicorn src.app:app --reload
```

### Seeding the database
```bash
curl -X POST "http://localhost:8000/seed"
```

### Loading rules from files
```bash
curl -X POST "http://localhost:8000/rules/load" \
  -F "files=@your_rules.yaml" \
  -F "files=@another_rules.csv"
```

## 📖 Example Usage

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

### Run CSC check
```bash
curl -X POST "http://localhost:8000/csc/by_los_id/12345"
```

### Get application info
```bash
curl "http://localhost:8000/los/12345/general_info"
```

## 🔐 Configuration

- **Database**: SQLite for local development, MySQL for LOS integration
- **CORS**: Enabled for all origins (development setup)
- **API Documentation**: Auto-generated with FastAPI
- **File Uploads**: Supports YAML (.yaml, .yml) and CSV (.csv) files

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [Pydantic Documentation](https://docs.pydantic.dev/)