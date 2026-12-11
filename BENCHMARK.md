Результаты нагрузочного тестирования (ДЗ-6)

Тестирование проводилось с помощью утилиты Apache Benchmark (1000 запросов, 10 одновременных соединений).  
Размер статического документа и динамической главной страницы полностью совпадает — 5997 байт.

Сводная таблица результатов

| № | Сценарий (`ab -n 1000 -c 10`) | Document Length | Requests per second | Time per request (mean) | Общее время |
| :-: | :--- | :-: | :-: | :-: | :-: |
| 1 | Статика напрямую через Nginx (`/bench.html`) | 5997 B | 3018.23 | 3.313 ms | 0.331 s |
| 2 | Статика напрямую через Gunicorn (`/static/bench.html`) | 5997 B | 456.72 | 21.895 ms | 2.190 s |
| 3 | Динамика напрямую через Gunicorn (`/`) | 5997 B | 178.06 | 56.160 ms | 5.616 s |
| 4 | Динамика через Nginx → Gunicorn без `proxy_cache` (`/`) | 5997 B | 179.34 | 55.759 ms | 5.576 s |
| 5 | Динамика через Nginx → Gunicorn с `proxy_cache` (`/`) | 5997 B | 8826.20 | 1.133 ms | 0.113 s |

Ответы на вопросы

1. Насколько быстрее отдаётся статика по сравнению с WSGI?
   Отдача статического файла через Nginx (`3018.23 req/sec`) быстрее отдачи того же статического файла через Gunicorn (`456.72 req/sec`) в 6.6 раза (`3018.23 / 456.72 ≈ 6.61`).
   По сравнению с генерацией динамической страницы через Gunicorn (`178.06 req/sec`) отдача статики через Nginx быстрее почти в 17 раз (`3018.23 / 178.06 ≈ 16.95`).

2. Во сколько раз ускоряет работу `proxy_cache`?
   Включение `proxy_cache` на Nginx ускоряет отдачу динамической страницы в 49.2 раза (`8826.20 / 179.34 ≈ 49.21`), так как Nginx отдаёт закэшированный ответ напрямую, не обращаясь к Gunicorn и базе данных на каждый запрос.

Полный вывод утилиты `ab`

1. Статика напрямую через Nginx (`http://nginx/bench.html`)

Server Software:        nginx/1.27.5
Server Hostname:        nginx
Server Port:            80

Document Path:          /bench.html
Document Length:        5997 bytes

Concurrency Level:      10
Time taken for tests:   0.331 seconds
Complete requests:      1000
Failed requests:        0
Total transferred:      6327000 bytes
HTML transferred:       5997000 bytes
Requests per second:    3018.23 [#/sec] (mean)
Time per request:       3.313 [ms] (mean)
Time per request:       0.331 [ms] (mean, across all concurrent requests)
Transfer rate:          18648.77 [Kbytes/sec] received


2. Статика напрямую через Gunicorn (`http://web:8000/static/bench.html`)

Server Software:        gunicorn
Server Hostname:        web
Server Port:            8000

Document Path:          /static/bench.html
Document Length:        5997 bytes

Concurrency Level:      10
Time taken for tests:   2.190 seconds
Complete requests:      1000
Failed requests:        0
Total transferred:      6362000 bytes
HTML transferred:       5997000 bytes
Requests per second:    456.72 [#/sec] (mean)
Time per request:       21.895 [ms] (mean)
Time per request:       2.190 [ms] (mean, across all concurrent requests)

3. Динамика напрямую через Gunicorn (`http://web:8000/`)

Server Software:        gunicorn
Server Hostname:        web
Server Port:            8000

Document Path:          /
Document Length:        5997 bytes

Concurrency Level:      10
Time taken for tests:   5.616 seconds
Complete requests:      1000
Failed requests:        0
Total transferred:      6293000 bytes
HTML transferred:       5997000 bytes
Requests per second:    178.06 [#/sec] (mean)
Time per request:       56.160 [ms] (mean)
Time per request:       5.616 [ms] (mean, across all concurrent requests)
Transfer rate:          1094.29 [Kbytes/sec] received

4. Динамика через Nginx → Gunicorn без `proxy_cache` (`http://nginx/`)

Server Software:        nginx/1.27.5
Server Hostname:        nginx
Server Port:            80

Document Path:          /
Document Length:        5997 bytes

Concurrency Level:      10
Time taken for tests:   5.576 seconds
Complete requests:      1000
Failed requests:        0
Total transferred:      6297000 bytes
HTML transferred:       5997000 bytes
Requests per second:    179.34 [#/sec] (mean)
Time per request:       55.759 [ms] (mean)
Time per request:       5.576 [ms] (mean, across all concurrent requests)
Transfer rate:          1102.86 [Kbytes/sec] received

5. Динамика через Nginx → Gunicorn с `proxy_cache` (`http://nginx/`)

Server Software:        nginx/1.27.5
Server Hostname:        nginx
Server Port:            80

Document Path:          /
Document Length:        5997 bytes

Concurrency Level:      10
Time taken for tests:   0.113 seconds
Complete requests:      1000
Failed requests:        0
Total transferred:      6318004 bytes
HTML transferred:       5997000 bytes
Requests per second:    8826.20 [#/sec] (mean)
Time per request:       1.133 [ms] (mean)
Time per request:       0.113 [ms] (mean, across all concurrent requests)
Transfer rate:          54457.02 [Kbytes/sec] received






