# Django + PostgreSQL Todo app

## 1. Environment
```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```
(The project and app are already created: `todo_project` and `tasks`; `tasks` is in `INSTALLED_APPS`.)

## 2. PostgreSQL database and user
```bash
sudo -u postgres psql
```
```sql
CREATE DATABASE todo_db;
CREATE USER todo_user WITH PASSWORD 'todo_password';
ALTER ROLE todo_user SET client_encoding TO 'utf8';
GRANT ALL PRIVILEGES ON DATABASE todo_db TO todo_user;
\c todo_db
GRANT ALL ON SCHEMA public TO todo_user;     -- needed on PostgreSQL 15+
ALTER USER todo_user CREATEDB;               -- lets `manage.py test` create a test DB
```
Settings read `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` from the environment,
defaulting to the values above.

## 3. Migrate and run
```bash
python manage.py makemigrations tasks
python manage.py migrate
python manage.py runserver
```
Open http://127.0.0.1:8000/tasks/

## 4. Inspect the table
```bash
psql -U todo_user -h localhost todo_db -c "SELECT * FROM tasks_todo;"
# or: python manage.py shell -> from tasks.models import Todo; Todo.objects.all()
```

## 5. Tests
```bash
python manage.py test
```

## Routes
| Page | URL | Name |
|---|---|---|
| List | /tasks/ | tasks:list |
| Create | /tasks/new/ | tasks:create |
| Detail | /tasks/<pk>/ | tasks:detail |
| Update | /tasks/<pk>/edit/ | tasks:update |
| Toggle complete (POST) | /tasks/<pk>/toggle/ | tasks:toggle |
| Delete (confirm + POST) | /tasks/<pk>/delete/ | tasks:delete |
