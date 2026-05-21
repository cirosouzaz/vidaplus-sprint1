#!/usr/bin/env python3
"""
Quick database test script
Run from project root: python test_db.py
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

print("=" * 60)
print("VidaPlus Database - Quick Test")
print("=" * 60)

try:
    print("\n1️⃣  Testing imports...")
    from app.core.config import settings
    from app.core.database import Base, engine
    from app.models import User, Appointment, Medication
    print("   ✅ All imports successful!")
    
    print("\n2️⃣  Checking database URL...")
    db_url = settings.database_url
    print(f"   Database: {db_url.split('@')[0]}@...")
    if 'postgresql' in db_url:
        print("   ✅ PostgreSQL configured")
    else:
        print("   ⚠️  Using non-PostgreSQL database")
    
    print("\n3️⃣  Checking models...")
    models_info = [
        ("User", User),
        ("Appointment", Appointment),
        ("Medication", Medication),
    ]
    for name, model in models_info:
        print(f"   ✅ {name} loaded - table: {model.__tablename__}")
    
    print("\n" + "=" * 60)
    print("✅ BANCO ESTÁ PRONTO!")
    print("=" * 60)
    print("\nPróximos passos:")
    print("  1. docker-compose up -d")
    print("  2. cd backend && alembic upgrade head")
    print("  3. Testar conexão!")
    
except Exception as e:
    print(f"\n❌ ERRO: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
