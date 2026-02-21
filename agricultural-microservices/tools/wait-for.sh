#!/usr/bin/env bash
# wait-for.sh - simple port wait script
# Usage: ./wait-for.sh host port [-- command args...]

HOST="$1"
PORT="$2"
shift 2 || true

if [ -z "$HOST" ] || [ -z "$PORT" ]; then
  echo "Usage: $0 host port [-- command args...]"
  exit 2
fi

echo "Waiting for $HOST:$PORT..."

# Try to use nc if available, otherwise use bash /dev/tcp
if command -v nc >/dev/null 2>&1; then
  while ! nc -z "$HOST" "$PORT"; do
    sleep 1
  done
else
  # Use bash TCP redirection (requires bash)
  while ! (echo > /dev/tcp/${HOST}/${PORT}) >/dev/null 2>&1; do
    sleep 1
  done
fi

echo "$HOST:$PORT is available!"

# If there's a command after '--', execute it
if [ "$1" = "--" ]; then
  shift
  exec "$@"
fi

exit 0
