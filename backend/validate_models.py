#!/usr/bin/env python3
"""
Database Schema Validation Script

This script validates that all models are properly defined and can be imported.
Run this to ensure the database setup is correct before migrations.

Usage:
    python validate_models.py
"""

import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

def validate_imports():
    """Validate that all imports work correctly."""
    print("📦 Validating imports...")
    try:
        from app.core.config import settings
        print("  ✓ Config loaded")
        
        from app.core.database import Base, engine, async_session_maker
        print("  ✓ Database engine configured")
        
        from app.models import (
            User, OAuthAccount, HealthProfile, Doctor,
            Appointment, Medication, MedicationDose,
            HealthMetric, Exam, Alert, UserPreferences, AIReport
        )
        print("  ✓ All 12 models imported successfully")
        
        from app.models import (
            UserStatus, AppointmentStatus, DoseStatus, AlertLevel,
            ExamType, HealthMetricType, RefStatus
        )
        print("  ✓ All 7 enums imported successfully")
        
        return True
    except ImportError as e:
        print(f"  ✗ Import error: {e}")
        return False
    except Exception as e:
        print(f"  ✗ Unexpected error: {e}")
        return False


def validate_models():
    """Validate model structure and relationships."""
    print("\n📋 Validating model structure...")
    try:
        from app.models import (
            User, OAuthAccount, HealthProfile, Doctor,
            Appointment, Medication, MedicationDose,
            HealthMetric, Exam, Alert, UserPreferences, AIReport
        )
        
        models = {
            'User': User,
            'OAuthAccount': OAuthAccount,
            'HealthProfile': HealthProfile,
            'Doctor': Doctor,
            'Appointment': Appointment,
            'Medication': Medication,
            'MedicationDose': MedicationDose,
            'HealthMetric': HealthMetric,
            'Exam': Exam,
            'Alert': Alert,
            'UserPreferences': UserPreferences,
            'AIReport': AIReport,
        }
        
        for name, model in models.items():
            # Check table name
            if hasattr(model, '__tablename__'):
                print(f"  ✓ {name:20} -> {model.__tablename__:20}")
            else:
                print(f"  ✗ {name:20} -> NO TABLE NAME")
                return False
        
        return True
    except Exception as e:
        print(f"  ✗ Model validation error: {e}")
        return False


def validate_database_config():
    """Validate database configuration."""
    print("\n🔧 Validating database configuration...")
    try:
        from app.core.config import settings
        
        db_url = settings.database_url
        print(f"  Database URL: {db_url.split('@')[0]}@...")
        
        if 'postgresql' in db_url:
            print("  ✓ PostgreSQL configured")
        elif 'sqlite' in db_url:
            print("  ⚠ SQLite configured (use PostgreSQL for production)")
        else:
            print(f"  ? Unknown database type: {db_url}")
        
        return True
    except Exception as e:
        print(f"  ✗ Config validation error: {e}")
        return False


def validate_alembic():
    """Validate Alembic is set up."""
    print("\n📚 Validating Alembic setup...")
    
    alembic_ini = backend_dir / "alembic.ini"
    alembic_dir = backend_dir / "alembic"
    env_py = alembic_dir / "env.py"
    versions_dir = alembic_dir / "versions"
    
    checks = [
        (alembic_ini, "alembic.ini"),
        (alembic_dir, "alembic/"),
        (env_py, "alembic/env.py"),
        (versions_dir, "alembic/versions/"),
    ]
    
    all_ok = True
    for path, name in checks:
        if path.exists():
            print(f"  ✓ {name:30} exists")
        else:
            print(f"  ✗ {name:30} NOT FOUND")
            all_ok = False
    
    return all_ok


def main():
    """Run all validations."""
    print("=" * 60)
    print("VidaPlus Database Schema Validation")
    print("=" * 60)
    
    checks = [
        ("Imports", validate_imports),
        ("Models", validate_models),
        ("Database Config", validate_database_config),
        ("Alembic Setup", validate_alembic),
    ]
    
    results = []
    for name, check in checks:
        try:
            result = check()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ {name} validation failed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status:10} {name}")
        all_passed = all_passed and passed
    
    print("=" * 60)
    
    if all_passed:
        print("\n✅ All validations passed!")
        print("\nNext steps:")
        print("  1. Create PostgreSQL database: createdb -U vidaplus vidaplus")
        print("  2. Run migrations: alembic upgrade head")
        print("  3. Start the API: python main.py")
        return 0
    else:
        print("\n❌ Some validations failed. Check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
