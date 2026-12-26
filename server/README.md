# Сервер для тренировки на macOS

В `original_main.pyc` находится оригинальный код приложения, извлечённый из
предоставленного `/Users/amina/Desktop/05/main.exe` (PyInstaller, Python 3.11).
Обработчики запросов не переписаны. `main.py` запускает их на macOS.
Flask 3.0.2, Werkzeug 3.0.1 и Flask-SQLAlchemy 3.1.1 соответствуют версиям
в exe; остальные зависимости закреплены в `requirements.txt` и могут
отличаться от версий в exe.

## Запуск

Из папки `mySuperSmallKvall`:

```bash
npm run server
```

Или открой `server/start.command` двойным кликом. Адрес API:
`http://127.0.0.1:5001`. Остановка — Ctrl+C в терминале.
Для React используй второй терминал и `npm run dev`.
Порт 5000 на этом маке занят другим процессом, поэтому выбран 5001.
Если нужен другой порт: `PORT=5002 npm run server`.

Нужен Python 3.11, поскольку используется оригинальный байткод.
На этом маке окружение уже подготовлено. При отсутствии `.venv` скрипт
создаст его и установит зависимости (для установки нужен интернет).

База SQLite создаётся автоматически в `server/instance/library.db`.
Она изначально пустая: сначала зарегистрируй пользователя, затем войди.
Данные сохраняются при перезапуске. Для полного сброса останови сервер
и удали `server/instance/library.db`.

## API из main.exe

Все запросы — **POST**. Передавай `Content-Type: application/json`.
Защищённые маршруты принимают токен в **теле JSON**:
`{"access_token": "..."}`, а не в заголовке Authorization.
Обновление использует `refresh_token` в JSON. CORS включён.

| Маршрут | Поля JSON помимо токена | Ответ при успехе |
| --- | --- | --- |
| `/register` | `username`, `password`; без токена | `message` |
| `/login` | `username`, `password`; без токена | `message`, `access_token`, `refresh_token`, `user_id` |
| `/refresh` | `refresh_token`; без access_token | `access_token`, `refresh_token` |
| `/blogs` | необязательно `shift`, `limit` | `{"blogs": [{"id": 1, "title": "...", "text": "..."}]}` |
| `/get_blog` | `blog_id` | `id`, `title`, `text` |
| `/add_blog` | `title`, `text` | `{"message": "ok"}` |
| `/edit_blog` | `blog_id`, `title`, `text` | `{"message": "ok"}` |
| `/delete_blog` | `blog_id` | `{"message": "ok"}` |
| `/get_messages` | `blog_id`; необязательно `shift`, `limit` | `{"messages": [{"id": 1, "text": "...", "user_id": 1, "username": "..."}]}` |
| `/add_message` | `blog_id`, `text` | `{"message": "ok"}` |
| `/edit_message` | `message_id`, `text` | `{"message": "ok"}` |
| `/delete_message` | `message_id` | `{"message": "ok"}` |

`shift` — номер страницы, начиная с 1; `limit` — размер страницы (по умолчанию 10).
В исходнике `shift` по умолчанию равен 0, поэтому для предсказуемой пагинации
передавай его явно. Регистрация и вход также принимают form-data.

Пример регистрации:

```bash
curl http://127.0.0.1:5001/register \
  -H 'Content-Type: application/json' \
  -d '{"username":"amina","password":"practice123"}'
```

Вход:

```bash
curl http://127.0.0.1:5001/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"amina","password":"practice123"}'
```

Пример запроса из React с Axios:

```js
const response = await axios.post('http://127.0.0.1:5001/blogs', {
  access_token: localStorage.getItem('access_token'),
  shift: 1,
  limit: 10,
})
console.log(response.data.blogs)
```

Корень `/` и GET-запросы не являются страницами приложения: открытие адреса
в браузере может вернуть 404 или 405. Проверяй API через POST.

Ошибки и их статусы сохранены из оригинального кода, включая опечатку
`Wrong blod_id!`. Проверка сценариев: `server/.venv/bin/python server/test_server.py`.
