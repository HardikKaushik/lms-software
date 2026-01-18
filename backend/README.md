# LMS Backend - Django REST API

## Setup

1. Create virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create `.env` file (optional - SQLite is used by default):
```bash
# Create .env file if you want to customize settings
# For local development, SQLite is used by default (no configuration needed)
# For PostgreSQL, set USE_POSTGRES=True in .env
```

4. Update `.env` with your configuration (only if using PostgreSQL or custom settings)

5. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

6. Create superuser:
```bash
python manage.py createsuperuser
```

7. Run server:
```bash
python manage.py runserver
```

## Database Configuration

**Default (Local Development):**
- Uses SQLite (no setup required)
- Database file: `db.sqlite3` in the backend directory

**PostgreSQL (Production):**
- Set `USE_POSTGRES=True` in `.env` file
- Configure database credentials in `.env`:
  ```
  USE_POSTGRES=True
  DB_NAME=lms_db
  DB_USER=postgres
  DB_PASSWORD=postgres
  DB_HOST=localhost
  DB_PORT=5432
  ```

## Docker Setup

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database on port 5432 (if using PostgreSQL)
- Redis on port 6379
- Django server on port 8000

## API Endpoints

- Authentication: `/api/auth/token/`
- Users: `/api/v1/users/`
- Leads: `/api/v1/leads/`
- Conversations: `/api/v1/conversations/`
- Social Integrations: `/api/v1/social/`
- Webhooks: `/api/v1/social/webhooks/meta/`

## Meta API Integration

1. Configure Meta App credentials in `.env`
2. Set up webhook URL in Meta App settings
3. Subscribe to webhooks via API or admin panel

