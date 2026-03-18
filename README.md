# EffectiveMobile Auth Service

Сервис реализует собственную систему аутентификации и авторизации (RBAC) без использования "из коробки" auth-системы фреймворка.

## Что реализовано

- Регистрация пользователя (`email`, `name`, `surname`, `patronymic`, `password`, `repeat_password`).
- Логин/логаут через JWT в cookie.
- Идентификация пользователя при последующих запросах по cookie `token`.
- Обновление профиля и мягкое удаление своего аккаунта (`is_active=False` + logout).
- Проверка доступа к ресурсам по собственным таблицам ролей и разрешений.
- Разделение ошибок:
  - `401` - пользователь не определен (нет/битый/просроченный токен, неактивный пользователь).
  - `403` - пользователь определен, но не имеет права на действие.
- Админский API для просмотра и изменения правил доступа.
- Mock-бизнес-эндпоинты (без таблиц БД), защищенные разрешениями.

## Схема управления доступом (RBAC)

Используются таблицы:

- `users` - учетные записи, включая статус `is_active`.
- `roles` - роли (например, `admin`, `user`).
- `permissions` - разрешения в формате `resource + action`.
- `role_permissions` - какие разрешения принадлежат роли.
- `user_roles` - какие роли назначены пользователю.

### Логика проверки доступа

1. Из cookie `token` извлекается JWT.
2. По `sub` (или `email`) определяется пользователь.
3. Если пользователь не найден или неактивен -> `401`.
4. Если пользователь найден, выполняется проверка наличия пары `resource/action` через:
   `users -> user_roles -> roles -> role_permissions -> permissions`.
5. Если разрешения нет -> `403`.

## Тестовые данные (миграция)

Миграция создает роли/права/связи и 2 пользователей:

- `admin@example.com` / `Admin123!` (роль `admin`)
- `user@example.com` / `User123!` (роль `user`)

Базовые права:

- Роль `user`: `users:read_self`, `users:update_self`, `users:delete_self`, `documents:read`.
- Роль `admin`: все права `user` + `users:*_any`, `documents:create`, `reports:read`, `access_rules:manage`.

## API

### Auth

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/logout`

### Users

- `GET /users/me`
- `PATCH /users/me`
- `DELETE /users/me`
- `GET /users/{user_id}` (нужно `users:read_any`)
- `PATCH /users/{user_id}` (нужно `users:update_any`)
- `DELETE /users/{user_id}` (нужно `users:delete_any`)

### Администрирование правил доступа (только `access_rules:manage`)

- `GET /access/permissions`
- `POST /access/permissions`
- `GET /access/roles`
- `POST /access/roles`
- `GET /access/roles/{role_id}/permissions`
- `PUT /access/roles/{role_id}/permissions`
- `GET /access/users/{user_id}/roles`
- `PUT /access/users/{user_id}/roles`

### Mock бизнес-ресурсы

- `GET /business/documents` (`documents:read`)
- `POST /business/documents` (`documents:create`)
- `GET /business/reports` (`reports:read`)

## Запуск

```bash
docker compose up --build
```

При старте контейнера выполняется `alembic upgrade head`, после чего приложение доступно на `http://localhost:8000`.


.env специально не добавил в .gitignore