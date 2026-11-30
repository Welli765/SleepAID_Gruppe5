#!/bin/bash

set -Eeuo pipefail

timestamp=$(date +%d-%m-%y_%H-%M-%S)

send_dir="/home/surin/send_to_flask"
send_file="${send_dir}/${timestamp}.sql.gz"

mkdir -p "$send_dir"

echo "Starting PostgreSQL backup..."

sudo -n -u postgres /usr/bin/pg_dump -d sleep_aid | gzip -c > "$send_file"

gzip -t "$send_file"

echo "Backup created:"
ls -lh "$send_file"

echo "Transferring backup..."

rsync -av "$send_file" surin@192.168.1.50:/home/surin/psql_data/

echo "Complete database successfully sent"
