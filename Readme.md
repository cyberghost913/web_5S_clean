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
### Безопасность
 - проект полнлостью работает внутри контейнера docker, что обеспечивает его изоляцию от хост-машины
 - пароли нигде не хранятся в открытом виде, при поступлении на сервер сразу же шифруются при помощи Argon2
 - чувствительные переменные вынесены в отдельный файл .env
 - добавлено логирование успешных и неуспешных регистраций/логинов
### Примеры работы через Postman
Регистрация
![](reg.png)
Логин
![](log.png)