#!/usr/bin/env python3
"""
Script to initialize Alembic structure and create the database migration.
Run this script to set up the Alembic directory structure.
"""

import os
import sys

# Add the backend directory to the Python path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

# Create alembic directories if they don't exist
alembic_dirs = [
    os.path.join(backend_dir, "alembic"),
    os.path.join(backend_dir, "alembic", "versions"),
]

for dir_path in alembic_dirs:
    os.makedirs(dir_path, exist_ok=True)
    # Create __init__.py if it's a versions directory
    if "versions" in dir_path:
        init_file = os.path.join(dir_path, ".gitkeep")
        open(init_file, "a").close()

print("✓ Alembic directories created successfully")

# Create alembic env.py if it doesn't exist
env_py_path = os.path.join(backend_dir, "alembic", "env.py")
if not os.path.exists(env_py_path):
    from logging.config import fileConfig
    # Env content will be created separately
    print("✓ Alembic env.py will be created")

print("\nTo create initial migration, run:")
print("  cd backend")
print("  alembic revision --autogenerate -m 'initial migration'")
print("  alembic upgrade head")
