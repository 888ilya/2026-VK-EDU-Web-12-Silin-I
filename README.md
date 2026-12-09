# 2026-VK-EDU-Web-12-Silin-I

# AskMe — сервис вопросов и ответов

## Запуск проекта в Docker

1. Клонируйте репозиторий и перейдите в директорию проекта:
   git clone <https://github.com/888ilya/2026-VK-EDU-Web-12-Silin-I.git>
   cd 2026-VK-EDU-Web-12-Silin-I

2. Создайте файл переменных окружения из шаблона:
   cp .env.docker.example .env.docker

3. Соберите и запустите контейнеры:
   docker compose up -d --build

4. Примените миграции (при первом запуске):
   docker compose exec web python manage.py migrate

## Проверка работы

- Главная страница (Nginx → Gunicorn с `proxy_cache`): `http://localhost/`
- Статика через Nginx: `http://localhost/sample.html` и `http://localhost/uploads/test.png`
- Простой WSGI-скрипт (GET/POST): `http://localhost:8081/?a=1&b=2`
- Результаты нагрузочного тестирования (`ab`): [BENCHMARK.md](BENCHMARK.md)