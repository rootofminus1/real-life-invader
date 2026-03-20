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

db:
    @echo "setting up db..."
    @mkdir -p db
    @if [ -f db/schema.sql ]; then \
        sqlite3 db/database.db < db/schema.sql; \
        echo "Database ready at db/database.db"; \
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
    @just db
    @just seed
