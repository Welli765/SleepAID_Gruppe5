#!/bin/bash

set -euo pipefail

INPUT_FILE="$1"

RESTORE_DB="lokaldb_restore"
TARGET_DB="lokaldb"
OLD_DB="lokaldb_old"

if [ -z "$INPUT_FILE" ] || [ ! -f "$INPUT_FILE" ]; then
    echo "ERROR: Backup file not found"
    exit 1
fi

echo "Checking backup integrity..."
gzip -t "$INPUT_FILE"

echo "Creating temporary database..."

sudo -u postgres dropdb --if-exists --force "$RESTORE_DB"
sudo -u postgres createdb "$RESTORE_DB"

echo "Restoring backup into temporary database..."

gzip -dc "$INPUT_FILE" | sudo -u postgres psql \
    -X -v ON_ERROR_STOP=1 -d "$RESTORE_DB"

echo "Backup restored successfully."


sudo -u postgres dropdb --if-exists --force "$OLD_DB"


DB_EXISTS=$(sudo -u postgres psql -d postgres -tAc \
    "SELECT 1 FROM pg_database WHERE datname='$TARGET_DB'")

if [ "$DB_EXISTS" = "1" ]; then

    echo "Disabling connections to existing database..."

    sudo -u postgres psql -d postgres -v ON_ERROR_STOP=1 \
        -c "ALTER DATABASE $TARGET_DB WITH ALLOW_CONNECTIONS false"

    echo "Terminating existing connections..."

    sudo -u postgres psql -d postgres -v ON_ERROR_STOP=1 -c "
    SELECT pg_terminate_backend(pid)
    FROM pg_stat_activity
    WHERE datname='$TARGET_DB'
    AND pid <> pg_backend_pid();
    "

    echo "Renaming old database..."

    sudo -u postgres psql -d postgres -v ON_ERROR_STOP=1 \
        -c "ALTER DATABASE $TARGET_DB RENAME TO $OLD_DB"

fi

echo "Promoting restored database..."

if ! sudo -u postgres psql -d postgres -v ON_ERROR_STOP=1 \
    -c "ALTER DATABASE $RESTORE_DB RENAME TO $TARGET_DB"; then

    echo "ERROR: Promotion failed. Attempting rollback..."

    if [ "$DB_EXISTS" = "1" ]; then
        sudo -u postgres psql -d postgres -v ON_ERROR_STOP=1 \
            -c "ALTER DATABASE $OLD_DB RENAME TO $TARGET_DB"

        sudo -u postgres psql -d postgres -v ON_ERROR_STOP=1 \
            -c "ALTER DATABASE $TARGET_DB WITH ALLOW_CONNECTIONS true"
    fi

    exit 1
fi

echo "New database successfully promoted."

# fjern gammel database kun after successful promotion
sudo -u postgres dropdb --if-exists --force "$OLD_DB"

echo "Database successfully replaced."
