#!/usr/bin/env python3
"""Database setup script - Initialize database and create schema."""
import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Load environment variables
load_dotenv()


def check_postgres_connection():
    """Check if PostgreSQL is accessible and user exists."""
    host = os.getenv("DB_HOST", "localhost")
    port = int(os.getenv("DB_PORT", "5432"))
    user = os.getenv("DB_USER", "accounting_user")
    password = os.getenv("DB_PASSWORD", "accounting_password")
    
    try:
        # Try to connect to postgres database
        conn = psycopg2.connect(
            host=host,
            port=port,
            database="postgres",
            user=user,
            password=password
        )
        conn.close()
        return True
    except psycopg2.OperationalError as e:
        error_msg = str(e).lower()
        if "role" in error_msg and "does not exist" in error_msg:
            return False
        elif "password authentication failed" in error_msg:
            print(f"✗ Password authentication failed for user '{user}'")
            print("\nPlease check your .env file and ensure the password is correct.")
            sys.exit(1)
        elif "could not connect" in error_msg:
            print("✗ Could not connect to PostgreSQL server")
            print("\nPlease ensure PostgreSQL is running:")
            print("  sudo systemctl start postgresql")
            sys.exit(1)
        else:
            print(f"✗ Connection error: {e}")
            sys.exit(1)


def create_database():
    """Create database if it doesn't exist."""
    host = os.getenv("DB_HOST", "localhost")
    port = int(os.getenv("DB_PORT", "5432"))
    database = os.getenv("DB_NAME", "accounting")
    user = os.getenv("DB_USER", "accounting_user")
    password = os.getenv("DB_PASSWORD", "accounting_password")
    
    # First check if user exists
    if not check_postgres_connection():
        print(f"✗ PostgreSQL user '{user}' does not exist")
        print("\nYou need to initialize PostgreSQL first.")
        print("Run the following command:")
        print("\n  ./scripts/init_postgres.sh\n")
        print("This will create the PostgreSQL user and database.")
        print("After that, run this script again.")
        sys.exit(1)
    
    # Connect to PostgreSQL default database
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            database="postgres",
            user=user,
            password=password
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (database,))
        exists = cursor.fetchone()
        
        if not exists:
            cursor.execute(f"CREATE DATABASE {database}")
            print(f"✓ Database '{database}' created successfully")
        else:
            print(f"✓ Database '{database}' already exists")
        
        cursor.close()
        conn.close()
    
    except Exception as e:
        print(f"✗ Error creating database: {e}")
        sys.exit(1)


def create_schema():
    """Create database schema."""
    from src.infrastructure.database.connection import get_database
    
    schema_file = Path(__file__).parent / "schema.sql"
    
    with open(schema_file, 'r') as f:
        schema_sql = f.read()
    
    try:
        db = get_database()
        db.execute_script(schema_sql)
        print("✓ Database schema created successfully")
    
    except Exception as e:
        print(f"✗ Error creating schema: {e}")
        sys.exit(1)


def main():
    """Main setup function."""
    print("=" * 60)
    print("Database Setup")
    print("=" * 60)
    print()
    
    print("Step 1: Creating database...")
    create_database()
    print()
    
    print("Step 2: Creating schema...")
    create_schema()
    print()
    
    print("=" * 60)
    print("Setup completed successfully!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Copy .env.example to .env and update credentials if needed")
    print("2. Import your CSV files using the Streamlit app")
    print("3. Run the app with: streamlit run src/ui/app.py")
    print()


if __name__ == "__main__":
    main()
