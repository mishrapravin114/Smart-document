#!/usr/bin/env bash

# Script to start the backend service defined by docker-compose.yml
# Launch this script from the root of the repository.

# Write all environment variables provided by azure into a .env file
# so that we can start the container without an azure release later.
env > .env

# Check if service is already running, and stop it.
running_id=$(docker compose ps -q)

if [ -n "$running_id" ] && [ "$running_id" != " " ]; then
    echo "Stopping running docker compose service $running_id"
    docker compose down
fi

echo "Launching docker-compose.yml from directory: $PWD"
docker compose up --build -d

# Run alembic DB migrations on starting the container automatically if
# the env var is set on the current env.
if [ "$AUTO_RUN_DB_MIGRATIONS_ON_STARTUP" = 1 ]; then
    backend_service_name="api"
    docker compose exec ${backend_service_name} bash -c 'alembic -c app/migration/alembic.ini upgrade head'
fi
