#!/bin/bash

set -euo pipefail

# Prevent multiple instances from running simultaneously
exec 9>/home/surin/backup_sleep_aid.lock
flock -n 9 || exit 0

# Timestamp
timestamp=$(date +%d-%m-%y_%H-%M-%S)

# Local backup directory and filename
backup_dir="/home/surin/backup"
backup_file="${backup_dir}/${timestamp}.psql.gz"

# Remote backup configuration
remote_host="surin@192.168.2.2"
remote_dir="/home/surin/backup"
remote_file="${remote_dir}/sleep_aid_latest.sql.gz"
remote_temp="${remote_dir}/.sleep_aid_latest.sql.gz.part"

# Ensure local directory exists
mkdir -p "$backup_dir"

echo "Creating PostgreSQL backup..."

# Export database
sudo -n -u postgres /usr/bin/pg_dump -O sleep_aid > /tmp/backup.psql

# Compress backup
gzip -f /tmp/backup.psql

# Move compressed backup into local backup directory
mv /tmp/backup.psql.gz "$backup_file"

# Verify compressed backup
gzip -t "$backup_file"

echo "Local backup created:"
ls -lh "$backup_file"

# Transfer to temporary remote filename
echo "Transferring backup to remote server..."

rsync -av "$backup_file" "${remote_host}:${remote_temp}"

# Replace remote backup only after successful transfer
ssh "$remote_host" "mv -f '${remote_temp}' '${remote_file}'"

echo "Remote backup successfully updated:"
echo "$remote_file"
