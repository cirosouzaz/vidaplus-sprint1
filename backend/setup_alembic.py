import os
import sys
from pathlib import Path

# Create alembic directory structure
backend_dir = Path(__file__).parent
alembic_dir = backend_dir / "alembic"
versions_dir = alembic_dir / "versions"

alembic_dir.mkdir(exist_ok=True)
versions_dir.mkdir(exist_ok=True)

# Create env.py
env_py_content = '''"""Alembic environment configuration for async PostgreSQL migrations."""

import asyncio
from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool
from alembic import context

# Import configuration and models
import sys
from pathlib import Path

# Add parent directory to path to import app
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.config import settings
from app.core.database import Base
from app.models import *  # noqa: F401, F403

config = context.config

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set the sqlalchemy.url from settings
config.set_main_option("sqlalchemy.url", settings.database_url)

# Target metadata for 'autogenerate' support
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.
    
    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well. By skipping the Engine creation
    we don't even need a DBAPI to be available.
    
    Calls to context.execute() here emit the given string to the
    script output.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    """Run migrations with the given connection."""
    context.configure(
        connection=connection, target_metadata=target_metadata
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """Run migrations in 'online' mode.
    
    In this scenario we need to create an Engine
    and associate a connection with the context.
    """
    connectable = create_async_engine(
        settings.database_url,
        poolclass=NullPool,
    )

    async with connectable.begin() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
'''

# Write env.py
env_py_path = alembic_dir / "env.py"
env_py_path.write_text(env_py_content)
print(f"✓ Created {env_py_path}")

# Create script.py.mako
script_mako_content = '''"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

"""
from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

# revision identifiers, used by Alembic.
revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    ${downgrades if downgrades else "pass"}
'''

script_mako_path = alembic_dir / "script.py.mako"
script_mako_path.write_text(script_mako_content)
print(f"✓ Created {script_mako_path}")

# Create initial migration file
migration_content = '''"""Initial migration - Create all tables

Revision ID: 001_initial
Revises: 
Create Date: 2026-05-21 18:04:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create initial database schema."""
    # Create enums
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE userstatus AS ENUM ('pendente_verificacao', 'ativo', 'suspenso');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE appointmentstatus AS ENUM ('agendada', 'realizada', 'cancelada');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE dosestatus AS ENUM ('tomou', 'pulou', 'pendente');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE alertlevel AS ENUM ('info', 'atencao', 'critico');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE examtype AS ENUM ('laboratorio', 'imagem', 'funcional');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE healthmetrictype AS ENUM ('pressao_arterial', 'glicemia', 'peso', 'temperatura', 'frequencia_cardiaca');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE refstatus AS ENUM ('baixo', 'normal', 'alto');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)

    # Create users table
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('full_name', sa.String(150), nullable=False),
        sa.Column('email', sa.String(254), nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=True),
        sa.Column('status', sa.Enum('pendente_verificacao', 'ativo', 'suspenso', name='userstatus'), nullable=False, server_default='pendente_verificacao'),
        sa.Column('email_verified', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('failed_logins', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('locked_until', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
    )
    op.create_index('idx_users_email', 'users', ['email'])

    # Create oauth_accounts table
    op.create_table('oauth_accounts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('provider', sa.String(50), nullable=False),
        sa.Column('provider_user_id', sa.String(255), nullable=False),
        sa.Column('access_token', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('provider', 'provider_user_id', name='uq_oauth_provider_user'),
    )
    op.create_index('idx_oauth_user_id', 'oauth_accounts', ['user_id'])

    # Create health_profiles table
    op.create_table('health_profiles',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('birth_date', sa.String(10), nullable=True),
        sa.Column('sex', sa.String(10), nullable=True),
        sa.Column('height_cm', sa.Float(), nullable=True),
        sa.Column('blood_type', sa.String(5), nullable=True),
        sa.Column('allergies', sa.Text(), nullable=True),
        sa.Column('chronic_conditions', sa.Text(), nullable=True),
        sa.Column('health_plan', sa.String(200), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id'),
    )

    # Create doctors table
    op.create_table('doctors',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('specialization', sa.String(100), nullable=True),
        sa.Column('crm', sa.String(50), nullable=True),
        sa.Column('phone', sa.String(20), nullable=True),
        sa.Column('email', sa.String(254), nullable=True),
        sa.Column('address', sa.String(300), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_doctors_user_id', 'doctors', ['user_id'])
    op.create_index('idx_doctors_is_active', 'doctors', ['is_active'])

    # Create appointments table
    op.create_table('appointments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('doctor_id', sa.Integer(), nullable=True),
        sa.Column('scheduled_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('status', sa.Enum('agendada', 'realizada', 'cancelada', name='appointmentstatus'), nullable=False, server_default='agendada'),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['doctor_id'], ['doctors.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_appointments_user_id', 'appointments', ['user_id'])
    op.create_index('idx_appointments_doctor_id', 'appointments', ['doctor_id'])
    op.create_index('idx_appointments_scheduled_at', 'appointments', ['scheduled_at'])

    # Create medications table
    op.create_table('medications',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('dosage', sa.String(100), nullable=False),
        sa.Column('frequency', sa.String(100), nullable=False),
        sa.Column('schedule_times', sa.Text(), nullable=True),
        sa.Column('start_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_medications_user_id', 'medications', ['user_id'])

    # Create medication_doses table
    op.create_table('medication_doses',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('medication_id', sa.Integer(), nullable=False),
        sa.Column('scheduled_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('taken_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.Enum('tomou', 'pulou', 'pendente', name='dosestatus'), nullable=False, server_default='pendente'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['medication_id'], ['medications.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_medication_doses_medication_id', 'medication_doses', ['medication_id'])
    op.create_index('idx_medication_doses_scheduled_at', 'medication_doses', ['scheduled_at'])

    # Create health_metrics table
    op.create_table('health_metrics',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('metric_type', sa.Enum('pressao_arterial', 'glicemia', 'peso', 'temperatura', 'frequencia_cardiaca', name='healthmetrictype'), nullable=False),
        sa.Column('value', sa.Float(), nullable=False),
        sa.Column('value2', sa.Float(), nullable=True),
        sa.Column('unit', sa.String(20), nullable=False),
        sa.Column('ref_status', sa.Enum('baixo', 'normal', 'alto', name='refstatus'), nullable=False, server_default='normal'),
        sa.Column('measured_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_health_metrics_user_id', 'health_metrics', ['user_id'])
    op.create_index('idx_health_metrics_measured_at', 'health_metrics', ['measured_at'])
    op.create_index('idx_health_metrics_metric_type', 'health_metrics', ['metric_type'])

    # Create exams table
    op.create_table('exams',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('doctor_id', sa.Integer(), nullable=True),
        sa.Column('exam_type', sa.Enum('laboratorio', 'imagem', 'funcional', name='examtype'), nullable=False),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('file_url', sa.String(500), nullable=True),
        sa.Column('exam_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['doctor_id'], ['doctors.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_exams_user_id', 'exams', ['user_id'])
    op.create_index('idx_exams_doctor_id', 'exams', ['doctor_id'])
    op.create_index('idx_exams_exam_date', 'exams', ['exam_date'])

    # Create alerts table
    op.create_table('alerts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('level', sa.Enum('info', 'atencao', 'critico', name='alertlevel'), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('source', sa.String(50), nullable=True),
        sa.Column('source_id', sa.Integer(), nullable=True),
        sa.Column('is_read', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_alerts_user_id', 'alerts', ['user_id'])
    op.create_index('idx_alerts_is_read', 'alerts', ['is_read'])
    op.create_index('idx_alerts_level', 'alerts', ['level'])

    # Create user_preferences table
    op.create_table('user_preferences',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('dashboard_layout', sa.Text(), nullable=True),
        sa.Column('theme', sa.String(20), nullable=False, server_default='light'),
        sa.Column('notifications_enabled', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('email_notifications', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('push_notifications', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('language', sa.String(10), nullable=False, server_default='pt-BR'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id'),
    )

    # Create ai_reports table
    op.create_table('ai_reports',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('attention_points', sa.Text(), nullable=True),
        sa.Column('tokens_used', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('model', sa.String(50), nullable=False, server_default='gpt-4'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_ai_reports_user_id', 'ai_reports', ['user_id'])
    op.create_index('idx_ai_reports_created_at', 'ai_reports', ['created_at'])


def downgrade() -> None:
    """Drop all tables and enums."""
    # Drop indexes
    op.drop_index('idx_ai_reports_created_at')
    op.drop_index('idx_ai_reports_user_id')
    
    op.drop_index('idx_alerts_level')
    op.drop_index('idx_alerts_is_read')
    op.drop_index('idx_alerts_user_id')
    
    op.drop_index('idx_exams_exam_date')
    op.drop_index('idx_exams_doctor_id')
    op.drop_index('idx_exams_user_id')
    
    op.drop_index('idx_health_metrics_metric_type')
    op.drop_index('idx_health_metrics_measured_at')
    op.drop_index('idx_health_metrics_user_id')
    
    op.drop_index('idx_medication_doses_scheduled_at')
    op.drop_index('idx_medication_doses_medication_id')
    
    op.drop_index('idx_medications_user_id')
    
    op.drop_index('idx_appointments_scheduled_at')
    op.drop_index('idx_appointments_doctor_id')
    op.drop_index('idx_appointments_user_id')
    
    op.drop_index('idx_doctors_is_active')
    op.drop_index('idx_doctors_user_id')
    
    op.drop_index('idx_oauth_user_id')
    op.drop_index('idx_users_email')

    # Drop tables
    op.drop_table('ai_reports')
    op.drop_table('user_preferences')
    op.drop_table('alerts')
    op.drop_table('exams')
    op.drop_table('health_metrics')
    op.drop_table('medication_doses')
    op.drop_table('medications')
    op.drop_table('appointments')
    op.drop_table('doctors')
    op.drop_table('health_profiles')
    op.drop_table('oauth_accounts')
    op.drop_table('users')

    # Drop enums
    op.execute('DROP TYPE IF EXISTS refstatus CASCADE')
    op.execute('DROP TYPE IF EXISTS healthmetrictype CASCADE')
    op.execute('DROP TYPE IF EXISTS examtype CASCADE')
    op.execute('DROP TYPE IF EXISTS alertlevel CASCADE')
    op.execute('DROP TYPE IF EXISTS dosestatus CASCADE')
    op.execute('DROP TYPE IF EXISTS appointmentstatus CASCADE')
    op.execute('DROP TYPE IF EXISTS userstatus CASCADE')
'''

migration_path = versions_dir / "001_initial.py"
migration_path.write_text(migration_content)
print(f"✓ Created {migration_path}")

print("\n✓ Alembic structure initialized successfully!")
print("\nNext steps:")
print("  1. Ensure PostgreSQL is running")
print("  2. Create the vidaplus database (if not exists)")
print("  3. Run: alembic upgrade head")
