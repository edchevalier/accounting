#!/bin/bash
# PostgreSQL Initialization Script
# Creates the database user and database for the Accounting application

set -e  # Exit on error

echo "============================================================"
echo "PostgreSQL Initialization"
echo "============================================================"
echo ""

# Load environment variables from .env if it exists
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
else
    echo "⚠ Warning: .env file not found. Using default values from .env.example"
    if [ -f .env.example ]; then
        export $(grep -v '^#' .env.example | xargs)
    fi
fi

# Set defaults if not provided
DB_USER=${DB_USER:-accounting_user}
DB_PASSWORD=${DB_PASSWORD:-accounting_password}
DB_NAME=${DB_NAME:-accounting}

echo "Configuration:"
echo "  Database Name: $DB_NAME"
echo "  Database User: $DB_USER"
echo ""

# Check if PostgreSQL is running
echo "Step 1: Checking PostgreSQL service..."
if ! sudo systemctl is-active --quiet postgresql; then
    echo "⚠ PostgreSQL is not running. Starting it..."
    sudo systemctl start postgresql
    echo "✓ PostgreSQL started"
else
    echo "✓ PostgreSQL is already running"
fi
echo ""

# Create user and database
echo "Step 2: Creating PostgreSQL user and database..."

sudo -u postgres psql <<EOF
-- Check if user exists, create if not
DO \$\$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '$DB_USER') THEN
        CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';
        RAISE NOTICE 'User $DB_USER created';
    ELSE
        RAISE NOTICE 'User $DB_USER already exists';
    END IF;
END
\$\$;

-- Grant CREATEDB privilege
ALTER USER $DB_USER CREATEDB;

-- Check if database exists, create if not
SELECT 'CREATE DATABASE $DB_NAME OWNER $DB_USER'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '$DB_NAME')\gexec

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;

-- Connect to the database and grant schema privileges
\c $DB_NAME
GRANT ALL ON SCHEMA public TO $DB_USER;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO $DB_USER;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO $DB_USER;

\q
EOF

echo ""
echo "✓ PostgreSQL user and database created successfully"
echo ""
echo "============================================================"
echo "Initialization completed!"
echo "============================================================"
echo ""
echo "Next step:"
echo "  Run: python scripts/setup_db.py"
echo "  This will create the database schema and tables."
echo ""
