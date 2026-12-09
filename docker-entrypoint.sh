#!/bin/sh
set -eu

mkdir -p /var/data/uploads
chown app:app /var/data /var/data/uploads
exec gosu app "$@"
