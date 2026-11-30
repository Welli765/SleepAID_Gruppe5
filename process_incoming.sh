#!/bin/bash

set -e

WATCH_DIR="/home/surin/psql_data"
PROCESSED_DIR="$WATCH_DIR/processed"
FAILED_DIR="$WATCH_DIR/failed"

mkdir -p "$PROCESSED_DIR" "$FAILED_DIR"

# Prevent multiple instances
exec 9>"$WATCH_DIR/process.lock"
flock -n 9 || exit 0

for FILE in "$WATCH_DIR"/*.sql.gz
do
    [ -f "$FILE" ] || continue

    echo "Processing: $FILE"

    if bash /home/surin/import_data.sh "$FILE"; then

        mv "$FILE" "$PROCESSED_DIR/"
        echo "Successfully imported: $FILE"

    else

        mv "$FILE" "$FAILED_DIR/"
        echo "Import failed: $FILE"

    fi
done

echo "Backup processing completed"
