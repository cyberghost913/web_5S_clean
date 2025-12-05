# MVP (ПАСЗИ ЛР 4)
Для запуска достаточно ввести команду docker-compose up --build, сайт будет доступен по адресу http://localhost:3000/
---
Краткая структура проекта:
```
/app
    /backend
        /alembic
        /app
            /auth
            /comments
            /news
            /users
            main.py
        Dockerfile
        alembic.ini
        requirements.txt
    /frontend
        /src
            /api
            /components
            /context
            /pages
            /styles
            App.jsx
            main.jsx
        Dockerfile
        index.html
        nginx.conf
docker-compose.yml
test_1.py
```