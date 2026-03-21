all:
    @echo "starting all... (hope you set up your db first)"
    @just backend & \
    just frontend & \
    just evil & \
    wait

backend:
    @echo "starting backend..."
    cd backend && . venv/bin/activate && fastapi dev

evil:
    cd evil && . venv/bin/activate && fastapi dev --port 9000

frontend:
    @echo "starting frontend..."
    cd frontend && npm run dev

# TODO: organize just db stuff more (messy for now)
db:
    @echo "setting up db..."
    @mkdir -p db
    @if [ -f db/schema.sql ]; then \
        sqlite3 db/database.db < db/schema.sql; \
        echo "Database ready at db/database.db"; \
    else \
        echo "No schema.sql found"; \
    fi

    @if [ -f db/logs-schema.sql ]; then \
        sqlite3 db/logs-database.db < db/logs-schema.sql; \
        echo "Database ready at db/logs-database.db"; \
    else \
        echo "No schema.sql found"; \
    fi

seed:
    @echo "seeding db..."
    @python3 db/seed.py
    @echo "done"

dbrebuild: 
    @echo "recreating db..."
    @rm -f db/database.db
    @rm -f db/logs-database.db
    @just db
    @just seed
