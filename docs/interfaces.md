# Интерфейсы модулей системы «Учёт заявок»

## Core — общее ядро
- User(id, username, password_hash, role)
- Ticket(id, title, description, author_id, priority, status)
- Status: NEW, IN_PROGRESS, WAITING, COMPLETED, REJECTED.

## DataAccess — доступ к данным
- add_user(user) -> User
- get_user(username: str) -> User | None
- add_ticket(ticket) -> Ticket
- get_ticket(ticket_id: int) -> Ticket | None
- list_tickets() -> list[Ticket]
- update_ticket(ticket) -> Ticket

## Auth — авторизация
- register(username: str, password: str) -> User
- login(username: str, password: str) -> User
- logout() -> None
- get_current_user() -> User | None
- check_permission(user, role: str) -> bool

## Requests — управление заявками
- create_request(title, description, author_id, priority) -> Ticket
- get_request(ticket_id: int) -> Ticket
- change_status(ticket_id: int, status: Status) -> Ticket
- assign_executor(ticket_id: int, executor_id: int) -> Ticket
- add_comment(ticket_id: int, text: str) -> Ticket

## Reports — отчётность
- get_status_summary() -> dict
- get_period_report(start_date, end_date) -> dict

## Notifications — уведомления
- send_status_notice(ticket) -> None
- send_assignment_notice(ticket) -> None

## UI — пользовательский интерфейс
- GET / — главная страница
- GET, POST /login — авторизация
- GET, POST /register — регистрация
- GET /tickets — список заявок
- GET, POST /tickets/create — создание заявки
- POST /tickets/status — изменение статуса
- GET /reports — отчётность
- POST /logout — выход из системы

## Форматы данных и ошибки

Обмен данными между серверными модулями осуществляется через объекты User, Ticket, перечисление Status, списки и словари Python.

Обработка ошибок:
- ValueError — некорректные входные данные.
- LookupError — объект не найден.
- PermissionError — недостаточно прав доступа.

HTTP-коды:
- 200 — успешная операция.
- 201 — объект создан.
- 400 — некорректные данные.
- 401 — требуется авторизация.
- 403 — доступ запрещён.
- 404 — объект не найден.

Изменения интерфейсов согласовываются между участниками команды до интеграции модулей.
## Дополнение интерфейсов DataAccess

### UserRepository
- get_user_by_id(user_id: int) -> User | None
- list_users() -> list[User]
- next_id() -> int

### TicketRepository
- next_id() -> int

### Правила хранения данных
- Пользователи хранятся в словаре по имени.
- Заявки хранятся в словаре по идентификатору.
- Повторяющиеся идентификаторы запрещены.
- Повторяющиеся имена пользователей запрещены.
- При обновлении отсутствующей заявки возникает LookupError.
- При дублировании записи возникает ValueError.

На этапе учебного прототипа используется хранение
данных в оперативной памяти. После перезапуска
приложения данные сбрасываются.

Подключение PostgreSQL планируется при дальнейшем
развитии проекта.
## Дополнение интерфейсов Auth

### AuthService
- AuthService(repository: UserRepository)
- register(username: str, password: str) -> User
- login(username: str, password: str) -> User
- logout() -> None
- get_current_user() -> User | None
- check_permission(user: User, role: str) -> bool

### Правила регистрации и авторизации
- Минимальная длина имени пользователя: 3 символа.
- Минимальная длина пароля: 8 символов.
- Пароли хранятся в виде хешей Werkzeug.
- Повторная регистрация запрещена.
- При регистрации назначается роль user.
- Некорректные данные вызывают ValueError.
- Неверные данные авторизации вызывают PermissionError.

### Иерархия ролей
- user — обычный пользователь.
- specialist — специалист.
- admin — администратор.

При интеграции с Flask будут использоваться
индивидуальные пользовательские сессии.
## Дополнение интерфейсов Notifications

### Notification
- ticket_id: int
- recipient_id: int
- message: str
- created_at: datetime
- is_read: bool

### NotificationService
- send_status_notice(ticket: Ticket) -> None
- send_assignment_notice(ticket: Ticket) -> None
- list_notifications(user_id: int) -> list[Notification]
- count_unread(user_id: int) -> int
- mark_all_as_read(user_id: int) -> None

### Правила формирования уведомлений
- При изменении статуса уведомляется автор заявки.
- При назначении исполнителя уведомляется исполнитель.
- Новые уведомления имеют статус непрочитанных.
- Пользователь получает только свои уведомления.
- При отсутствии исполнителя возникает ValueError.
- Уведомления хранятся в оперативной памяти.
## Дополнение интерфейсов Requests

### RequestService
- RequestService(ticket_repository, user_repository, notifications)
- create_request(title, description, author_id, priority) -> Ticket
- get_request(ticket_id: int) -> Ticket
- list_requests() -> list[Ticket]
- change_status(ticket_id: int, status: Status) -> Ticket
- assign_executor(ticket_id: int, executor_id: int) -> Ticket
- add_comment(ticket_id: int, text: str) -> Ticket
- filter_by_status(status: Status) -> list[Ticket]
- get_user_requests(user_id: int) -> list[Ticket]

### Правила обработки заявок
- Автор заявки должен существовать в системе.
- Идентификатор заявки формируется автоматически.
- Исполнитель должен иметь роль specialist или admin.
- При изменении статуса уведомляется автор заявки.
- При назначении исполнителя формируется уведомление.
- Пустые комментарии запрещены.
- Отсутствие объекта вызывает LookupError.
- Некорректные данные вызывают ValueError.
- Недопустимая роль исполнителя вызывает PermissionError.

### Зависимости модуля
- Core — модели и валидация данных.
- DataAccess — хранение пользователей и заявок.
- Notifications — формирование уведомлений.## Дополнение интерфейсов Reports

### ReportService
- ReportService(repository: TicketRepository)
- get_status_summary() -> dict
- get_period_report(start_date: datetime, end_date: datetime) -> dict
- get_executor_summary() -> dict

### Формат статистического отчета
- total — общее количество заявок.
- completed — количество выполненных заявок.
- completion_rate — процент выполнения.
- by_status — распределение заявок по статусам.
- by_priority — распределение заявок по приоритетам.

### Правила формирования отчетов
- Статистика формируется на основе данных TicketRepository.
- При отсутствии заявок процент выполнения равен нулю.
- Поддерживается фильтрация по периоду создания.
- Границы периода включаются в выборку.
- Некорректный диапазон дат вызывает ValueError.
- Поддерживается статистика по исполнителям.

### Зависимости модуля
- Core — модели заявок и перечисления.
- DataAccess — получение данных из репозитория.


