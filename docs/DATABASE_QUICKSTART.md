# Database Quick Start Guide

## 🚀 Getting Started

### 1. Prerequisites

Ensure you have:
- Python 3.10+
- PostgreSQL 16 installed and running
- pip or virtual environment

### 2. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Set Up Environment

Copy and configure `.env`:

```bash
cp ../.env.example ../.env
```

Update the `DATABASE_URL` in `.env` if needed:
```
DATABASE_URL=postgresql+asyncpg://vidaplus:vidaplus@localhost:5432/vidaplus
```

### 4. Create PostgreSQL Database

```bash
# Connect as PostgreSQL admin
psql -U postgres

# In psql shell:
CREATE USER vidaplus WITH PASSWORD 'vidaplus';
CREATE DATABASE vidaplus OWNER vidaplus;
GRANT ALL PRIVILEGES ON DATABASE vidaplus TO vidaplus;
\q
```

Or run directly:
```bash
psql -U postgres -c "CREATE USER vidaplus WITH PASSWORD 'vidaplus';"
psql -U postgres -c "CREATE DATABASE vidaplus OWNER vidaplus;"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE vidaplus TO vidaplus;"
```

### 5. Initialize Alembic & Create Tables

```bash
# From backend directory
python setup_alembic.py

# Apply initial migration to create all tables
alembic upgrade head
```

### 6. Verify Setup

```bash
# Check migration status
alembic current

# Test database connection from Python
python -c "from app.core.database import engine; print('Database configured:', engine.url)"
```

## 📊 Database Schema

All tables have been created with:
- ✅ 13 main tables (users, appointments, medications, health metrics, etc.)
- ✅ 7 PostgreSQL ENUM types for data integrity
- ✅ 20+ strategic indexes for query performance
- ✅ Foreign key constraints with CASCADE/SET NULL policies
- ✅ Timestamps with timezone support (TIMESTAMPTZ)
- ✅ Soft delete support for doctors (is_active flag)

See `docs/DATABASE.md` for detailed schema documentation.

## 🔄 Using the Database in Your Code

### Async Session Example

```python
from sqlalchemy import select
from app.core.database import async_session_maker
from app.models import User

async def get_user_by_email(email: str):
    async with async_session_maker() as session:
        result = await session.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
```

### Dependency Injection in FastAPI

```python
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db_session

@app.get("/users/{user_id}")
async def get_user(user_id: int, session: AsyncSession = Depends(get_db_session)):
    user = await session.get(User, user_id)
    return user
```

## 🛠 Common Alembic Commands

```bash
# Create a new migration (after modifying models)
alembic revision --autogenerate -m "Add column X to table Y"

# Apply all pending migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Show migration history
alembic history

# Show current migration version
alembic current

# Create empty migration for manual SQL
alembic revision -m "Manual migration description"
```

## 🔍 Query Examples

```python
from sqlalchemy import select, and_
from app.models import User, Medication, MedicationDose
from app.models import DoseStatus

# Get user with health profile
async def get_user_health(user_id: int):
    async with async_session_maker() as session:
        user = await session.get(User, user_id, options=[selectinload(User.health_profile)])
        return user

# Get pending medication doses for today
async def get_pending_doses(user_id: int, date: date):
    async with async_session_maker() as session:
        result = await session.execute(
            select(MedicationDose)
            .join(Medication)
            .where(
                and_(
                    Medication.user_id == user_id,
                    MedicationDose.status == DoseStatus.PENDENTE,
                    func.date(MedicationDose.scheduled_at) == date
                )
            )
        )
        return result.scalars().all()

# Get all active doctors for a user
async def get_user_doctors(user_id: int):
    async with async_session_maker() as session:
        result = await session.execute(
            select(Doctor)
            .where(
                and_(
                    Doctor.user_id == user_id,
                    Doctor.is_active == True
                )
            )
        )
        return result.scalars().all()
```

## 📝 Migration Best Practices

1. **Always use migrations** for schema changes
2. **Auto-generate when possible**: `alembic revision --autogenerate`
3. **Review generated migrations** before applying
4. **Test migrations** in development first
5. **Keep migrations simple** - one logical change per migration
6. **Never edit applied migrations** - create new ones instead

## 🔐 Security Reminders

- Never commit `.env` files with real credentials
- Use strong passwords in production
- Enable SSL/TLS for database connections
- Regularly backup the database
- Consider encryption for sensitive health data
- Implement role-based access control in PostgreSQL

## 📚 File Structure

```
backend/
├── alembic/                      # Migration scripts
│   ├── env.py                   # Alembic config (async)
│   ├── script.py.mako           # Migration template
│   └── versions/
│       └── 001_initial.py       # Initial schema migration
├── alembic.ini                  # Alembic INI config
├── setup_alembic.py             # Initialization script
├── requirements.txt
├── app/
│   ├── core/
│   │   ├── config.py            # Database URL from .env
│   │   └── database.py          # SQLAlchemy setup
│   ├── models/
│   │   └── __init__.py          # All 12 models + enums
│   ├── api/
│   ├── main.py
│   └── __init__.py
└── tests/
```

## 🐛 Troubleshooting

### "Database does not exist"
```bash
# Create the database
createdb -U vidaplus vidaplus
```

### "Connection refused" on localhost:5432
```bash
# Ensure PostgreSQL is running
# macOS with Homebrew: brew services start postgresql@16
# Linux: sudo systemctl start postgresql
# Windows: Check Services app for PostgreSQL
```

### Migration failed
```bash
# Check current migration
alembic current

# Downgrade to previous version
alembic downgrade -1

# Then fix the migration and re-apply
```

### Model changes not reflected
```bash
# Make sure models are imported in alembic/env.py
# Create new migration
alembic revision --autogenerate -m "description"

# Verify before applying
alembic upgrade head
```

## 📖 Related Documentation

- Full schema documentation: `docs/DATABASE.md`
- SQLAlchemy 2.0 async: https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html
- Alembic: https://alembic.sqlalchemy.org/
- PostgreSQL docs: https://www.postgresql.org/docs/16/

---

**Database created on**: 2026-05-21  
**PostgreSQL version**: 16  
**SQLAlchemy version**: 2.0.35  
**Alembic version**: 1.13.3
