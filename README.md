# 🏔️ FSTR Pereval API - REST API для Федерация спортивного туризма России

## 📋 О проекте

Этот проект представляет собой REST API для мобильного приложения, которое позволяет туристам отправлять данные о горных перевалах в Федерацию спортивного туризма России (ФСТР). Проект разработан как итоговое задание курса SkillFactory.

### Основные возможности:
- 📱 Туристы могут отправлять данные о перевалах через мобильное приложение
- 👮 Модераторы ФСТР проверяют и верифицируют данные
- 🔍 Пользователи могут просматривать статус своих отправок
- ✏️ Редактирование данных, пока они не прошли модерацию

## 🚀 Быстрый старт

### Предварительные требования
- Python 3.11+
- PostgreSQL 15+ (или SQLite для разработки)
- Git

### Установка и запуск

1. **Клонируйте репозиторий**
```bash
git clone https://github.com/ваш-username/fstr-project.git
cd fstr-project
```

2. **Создайте виртуальное окружение**
```bash
python -m venv venv
source venv/bin/activate  # Для Linux/Mac
venv\Scripts\activate     # Для Windows
```

3. **Установите необходимые компоненты**
```bash
pip install Django
pip install djangorestframework
pip install psycopg2
pip install python-dotenv
pip install dj-database-url
```

4. **Настройте базу данных
Создайте файл .env в корне проекта со следующим содержимым:**
```
# Для PostgreSQL
FSTR_DB_HOST=localhost
FSTR_DB_PORT=5432
FSTR_DB_LOGIN=postgres
FSTR_DB_PASS=ваш_пароль
FSTR_DB_NAME=pereval_db

# Для SQLite (проще)
DJANGO_SECRET_KEY=ваш-секретный-ключ-из-32-символов
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

5. **Примените миграции**
```bash
python manage.py makemigrations
python manage.py migrate
```

6. **Создайте администратора**
```bash
python manage.py createsuperuser
# Следуйте инструкциям на экране
```

7. **Запустите сервер**
```bash
python manage.py runserver
```

## 📚 Документация API

### Базовый URL
http://localhost:8000/api/v1/

### 🔌Доступные методы API
1. **Создать новый перевал**

    POST /submitData/

Описание: Создает новую запись о перевале. Статус автоматически устанавливается в "new".
Пример тела запроса:
```json
{
    "beauty_title": "пер. ",
    "title": "Пхия",
    "other_titles": "Триев",
    "connect": "",
    "add_time": "2021-09-22 13:18:13",
    "user": {
        "email": "test@example.com",
        "phone": "79031234567",
        "fam": "Пупкин",
        "name": "Василий",
        "otc": "Иванович"
    },
    "coords": {
        "latitude": 45.3842,
        "longitude": 7.1525,
        "height": 1200
    },
    "level": {
        "winter": "",
        "summer": "1А",
        "autumn": "1А",
        "spring": ""
    },
    "images": [
        {
            "title": "Седловина",
            "data": "base64_encoded_image_string"
        }
    ]
}
```

2. **Получение перевала по ID**

    GET /api/v1/submitData/{id}

Описание: Возвращает полную информацию о перевале по его ID. Пример ответа на запрос:
```json
{
    "id": 1,
    "beauty_title": "пер. ",
    "title": "Пхия",
    "other_titles": "Триев",
    "connect": "",
    "add_time": "2021-09-22T13:18:13Z",
    "status": "new",
    "date_added": "2024-01-15T10:30:00Z",
    "user": {
        "email": "test@example.com",
        "phone": "79031234567",
        "fam": "Пупкин",
        "name": "Василий",
        "otc": "Иванович"
    },
    "coords": {
        "latitude": 45.3842,
        "longitude": 7.1525,
        "height": 1200
    },
    "level": {
        "winter": "",
        "summer": "1А",
        "autumn": "1А",
        "spring": ""
    },
    "images": [
        {
            "id": 1,
            "title": "Седловина",
            "data": "base64_encoded_string"
        }
    ],
    "raw_data": { ... }
}
```

3. **Редактирование перевала**

    PATCH /api/v1/submitData/{id}/

Описание: Редактирует существующий перевал. Работает только если статус = "new".

- ✅ Можно редактировать: название, координаты, уровни сложности, изображения
- ❌ Нельзя редактировать: данные пользователя (email, телефон, ФИО)

4. **Получение списка пользователей**

    GET /api/v1/submitData/list/

Описание: Возвращает список перевалов с поддержкой фильтрации. Примеры запросов:
```text
GET /api/v1/submitData/list/?user__email=test@example.com
GET /api/v1/submitData/list/?status=new
GET /api/v1/submitData/list/?user__email=test@example.com&status=pending
```

