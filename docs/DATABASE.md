# VidaPlus Database Setup

## Overview

This document describes the VidaPlus database implementation using:
- **SGBD**: PostgreSQL 16
- **ORM**: SQLAlchemy 2.0 (with declarative mapping using `Mapped[]`)
- **Migrations**: Alembic

## Database Schema

### Entities Overview

```
USERS ──1──< OAUTH_ACCOUNTS
      ──1──1 HEALTH_PROFILES
      ──1──< DOCTORS
      ──1──< APPOINTMENTS >──N── DOCTORS
      ──1──< MEDICATIONS ──1──< MEDICATION_DOSES
      ──1──< HEALTH_METRICS
      ──1──< EXAMS >──N── DOCTORS
      ──1──< ALERTS
      ──1──1 USER_PREFERENCES
      ──1──< AI_REPORTS
```

### Tables

#### users
Core user authentication and account data.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PK, autoincrement | User identifier |
| full_name | VARCHAR(150) | NOT NULL | Full name |
| email | VARCHAR(254) | UNIQUE, NOT NULL | Email (login) |
| password_hash | VARCHAR(255) | nullable | NULL for OAuth accounts |
| status | ENUM | NOT NULL | `pendente_verificacao` / `ativo` / `suspenso` |
| email_verified | BOOLEAN | default FALSE | Email verification status |
| failed_logins | INTEGER | default 0 | Failed login attempts (for account lock) |
| locked_until | TIMESTAMPTZ | nullable | Account lock expiration |
| created_at | TIMESTAMPTZ | server_default | Creation timestamp |
| updated_at | TIMESTAMPTZ | on_update | Last update timestamp |

#### oauth_accounts
OAuth provider accounts linked to users.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PK | Account ID |
| user_id | INTEGER | FK → users (CASCADE) | User reference |
| provider | VARCHAR(50) | NOT NULL | OAuth provider (e.g., "google") |
| provider_user_id | VARCHAR(255) | NOT NULL | User ID from provider |
| access_token | TEXT | nullable | Stored OAuth token |
| created_at | TIMESTAMPTZ | - | Creation timestamp |

**Unique Index**: `(provider, provider_user_id)`

#### health_profiles
One-to-one user health profile.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | PK |
| user_id | INTEGER | FK UNIQUE → users |
| birth_date | VARCHAR(10) | ISO 8601 (YYYY-MM-DD) |
| sex | VARCHAR(10) | M / F / outro |
| height_cm | FLOAT | Height in centimeters |
| blood_type | VARCHAR(5) | A+, O-, B+, etc. |
| allergies | TEXT | Free text |
| chronic_conditions | TEXT | Free text |
| health_plan | VARCHAR(200) | Health insurance info |
| updated_at | TIMESTAMPTZ | Last update timestamp |

#### doctors
Doctors linked to users (soft delete via `is_active`).

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PK | Doctor ID |
| user_id | INTEGER | FK → users (CASCADE) | User reference |
| name | VARCHAR(200) | NOT NULL | Doctor's full name |
| specialization | VARCHAR(100) | nullable | Medical specialty |
| crm | VARCHAR(50) | nullable | Medical license number |
| phone | VARCHAR(20) | nullable | Contact phone |
| email | VARCHAR(254) | nullable | Contact email |
| address | VARCHAR(300) | nullable | Medical office address |
| is_active | BOOLEAN | default TRUE | Soft delete flag |
| created_at | TIMESTAMPTZ | - | Creation timestamp |
| updated_at | TIMESTAMPTZ | - | Last update timestamp |

#### appointments
Medical appointments with automatic status based on date.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PK | Appointment ID |
| user_id | INTEGER | FK → users (CASCADE) | User reference |
| doctor_id | INTEGER | FK → doctors (SET NULL) | Doctor reference |
| scheduled_at | TIMESTAMPTZ | NOT NULL | Appointment date/time |
| status | ENUM | NOT NULL | `agendada` / `realizada` / `cancelada` |
| notes | TEXT | nullable | Appointment notes |
| created_at | TIMESTAMPTZ | - | Creation timestamp |
| updated_at | TIMESTAMPTZ | - | Last update timestamp |

#### medications
Prescribed medications with adherence tracking.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | PK |
| user_id | INTEGER | FK → users (CASCADE) |
| name | VARCHAR(200) | Medication name |
| dosage | VARCHAR(100) | E.g., "500mg", "2 tablets" |
| frequency | VARCHAR(100) | E.g., "2x diariamente" |
| schedule_times | TEXT | JSON: ["08:00", "20:00"] |
| start_date | TIMESTAMPTZ | Start date |
| end_date | TIMESTAMPTZ | nullable - End date |
| notes | TEXT | nullable - Additional notes |
| created_at | TIMESTAMPTZ | Creation timestamp |
| updated_at | TIMESTAMPTZ | Last update timestamp |

#### medication_doses
Individual medication doses for adherence tracking.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | PK |
| medication_id | INTEGER | FK → medications (CASCADE) |
| scheduled_at | TIMESTAMPTZ | Scheduled time for dose |
| taken_at | TIMESTAMPTZ | nullable - When actually taken |
| status | ENUM | `tomou` / `pulou` / `pendente` |
| created_at | TIMESTAMPTZ | Creation timestamp |
| updated_at | TIMESTAMPTZ | Last update timestamp |

#### health_metrics
Tracked health measurements (blood pressure, glucose, weight, etc.).

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | PK |
| user_id | INTEGER | FK → users (CASCADE) |
| metric_type | ENUM | `pressao_arterial` / `glicemia` / `peso` / `temperatura` / `frequencia_cardiaca` |
| value | FLOAT | Primary value |
| value2 | FLOAT | nullable - Secondary value (e.g., diastolic for BP) |
| unit | VARCHAR(20) | E.g., "mmHg", "mg/dL", "kg" |
| ref_status | ENUM | `baixo` / `normal` / `alto` (computed at insertion) |
| measured_at | TIMESTAMPTZ | Measurement date/time |
| created_at | TIMESTAMPTZ | Creation timestamp |

#### exams
Medical exam results and test files.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | PK |
| user_id | INTEGER | FK → users (CASCADE) |
| doctor_id | INTEGER | FK → doctors (SET NULL) |
| exam_type | ENUM | `laboratorio` / `imagem` / `funcional` |
| name | VARCHAR(200) | Exam name |
| description | TEXT | nullable - Description |
| file_url | VARCHAR(500) | nullable - S3/MinIO URL |
| exam_date | TIMESTAMPTZ | Exam date |
| created_at | TIMESTAMPTZ | Creation timestamp |
| updated_at | TIMESTAMPTZ | Last update timestamp |

#### alerts
System-generated alerts (from scheduler).

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | PK |
| user_id | INTEGER | FK → users (CASCADE) |
| level | ENUM | `info` / `atencao` / `critico` |
| title | VARCHAR(255) | Alert title |
| message | TEXT | Alert message |
| source | VARCHAR(50) | nullable - Source type (e.g., "medication", "health_metric") |
| source_id | INTEGER | nullable - Source object ID |
| is_read | BOOLEAN | default FALSE |
| created_at | TIMESTAMPTZ | Creation timestamp |

#### user_preferences
One-to-one user UI and notification preferences.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | PK |
| user_id | INTEGER | FK UNIQUE → users |
| dashboard_layout | TEXT | JSON - Widget configuration |
| theme | VARCHAR(20) | "light" or "dark" |
| notifications_enabled | BOOLEAN | default TRUE |
| email_notifications | BOOLEAN | default TRUE |
| push_notifications | BOOLEAN | default TRUE |
| language | VARCHAR(10) | default "pt-BR" |
| created_at | TIMESTAMPTZ | Creation timestamp |
| updated_at | TIMESTAMPTZ | Last update timestamp |

#### ai_reports
AI-generated health analysis reports.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | PK |
| user_id | INTEGER | FK → users (CASCADE) |
| title | VARCHAR(255) | Report title |
| content | TEXT | Full report content |
| summary | TEXT | nullable - Brief summary |
| attention_points | TEXT | nullable - JSON list of concerns |
| tokens_used | INTEGER | OpenAI token count |
| model | VARCHAR(50) | Model used (e.g., "gpt-4") |
| created_at | TIMESTAMPTZ | Creation timestamp |

## Setup Instructions

### 1. Prerequisites

```bash
# Install PostgreSQL 16
# Create a database user for VidaPlus
psql -U postgres -c "CREATE USER vidaplus WITH PASSWORD 'vidaplus';"
psql -U postgres -c "CREATE DATABASE vidaplus OWNER vidaplus;"
```

### 2. Initialize Alembic

```bash
cd backend
python setup_alembic.py
```

This creates:
- `alembic/` - Migration scripts directory
- `alembic/env.py` - Alembic environment configuration
- `alembic/versions/` - Migration versions
- `alembic/versions/001_initial.py` - Initial schema migration

### 3. Run Migrations

```bash
# Apply all migrations
alembic upgrade head

# Check migration history
alembic history

# Downgrade to specific version (if needed)
alembic downgrade -1
```

### 4. Creating New Migrations

After modifying models:

```bash
# Auto-generate migration (requires SQLAlchemy models to be correct)
alembic revision --autogenerate -m "description of change"

# Create empty migration for manual changes
alembic revision -m "description of change"
```

## Design Decisions

### Soft Delete (Doctors)
- `is_active` boolean flag allows historical reference preservation
- Appointments and exams reference deleted doctors via soft delete
- Queries should filter `WHERE is_active = true` for active doctors

### ENUM Types
- Defined in PostgreSQL (not just application level)
- Ensures database integrity even with direct SQL access
- Types: `userstatus`, `appointmentstatus`, `dosestatus`, `alertlevel`, `examtype`, `healthmetrictype`, `refstatus`

### TIMESTAMPTZ for All Dates
- Proper timezone handling across different regions
- Server-side defaults use `now()` function
- All timestamps include timezone information

### JSON Fields (TEXT type)
- `schedule_times` (medications), `dashboard_layout`, `attention_points`
- Flexible schema without JSONB overhead (unless indexing needed)
- Can be migrated to JSONB if internal field indexing required

### Indexes
- Created on foreign keys and frequently queried columns
- Improves query performance for:
  - Email lookups
  - Medication adherence queries
  - Health metrics by date/type
  - Appointment scheduling
  - Alert status checks

## File Structure

```
backend/
├── alembic/
│   ├── env.py              # Alembic configuration (async)
│   ├── script.py.mako      # Migration template
│   └── versions/
│       ├── 001_initial.py  # Initial schema
│       └── ...             # Future migrations
├── alembic.ini             # Alembic configuration file
├── setup_alembic.py        # Initialization script
├── app/
│   ├── core/
│   │   ├── config.py       # Database URL configuration
│   │   └── database.py     # SQLAlchemy engine & session
│   ├── models/
│   │   └── __init__.py     # All SQLAlchemy models
│   └── ...
└── requirements.txt        # Dependencies (sqlalchemy, alembic, asyncpg)
```

## Model Import

```python
# Import all models
from app.models import (
    User, OAuthAccount, HealthProfile, Doctor,
    Appointment, Medication, MedicationDose,
    HealthMetric, Exam, Alert, UserPreferences, AIReport
)

# Import enums
from app.models import (
    UserStatus, AppointmentStatus, DoseStatus, AlertLevel,
    ExamType, HealthMetricType, RefStatus
)
```

## Async Database Usage

```python
from app.core.database import get_db_session

async def get_user_health(user_id: int):
    async with get_db_session() as session:
        user = await session.execute(
            select(User).where(User.id == user_id)
        )
        return user.scalar_one_or_none()
```

## Security Notes

- Password hashes: Use bcrypt via `passlib` (not stored plaintext)
- Sensitive data: Consider pgcrypto or application-level encryption for allergies/conditions
- OAuth tokens: Stored in database; consider encryption for production
- Email verification: Implement token-based verification flow
- Account locking: Implement after failed login attempts (use `failed_logins` & `locked_until`)

## Maintenance

### Backup
```bash
pg_dump -U vidaplus vidaplus > backup.sql
```

### Restore
```bash
psql -U vidaplus vidaplus < backup.sql
```

### Monitor Migrations
```bash
# Check current migration version
alembic current

# List all migrations
alembic history
```
