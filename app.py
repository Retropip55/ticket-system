import os
import secrets
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash, abort
)

from backend.core.models import Status, Priority, Role, User
from werkzeug.security import generate_password_hash
from backend.data_access.sqlite_repositories import (
    SQLiteUserRepository, SQLiteTicketRepository
)
from backend.auth.service import AuthService
from backend.notifications.sqlite_service import SQLiteNotificationService
from backend.requests.service import RequestService
from backend.reports.service import ReportService


def create_app():
    app = Flask(
        __name__,
        template_folder="frontend/ui/templates",
        static_folder="frontend/ui/static"
    )

    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax"
    )

    users = SQLiteUserRepository()
    tickets = SQLiteTicketRepository()
    notifications = SQLiteNotificationService()
    requests = RequestService(tickets, users, notifications)
    reports = ReportService(tickets)

    admin_password = os.environ.get("TICKET_ADMIN_PASSWORD")

    if admin_password and users.get_user("admin") is None:
        if len(admin_password) < 8:
            raise ValueError("Admin password must contain at least 8 characters")
        users.add_user(User(
            id=users.next_id(),
            username="admin",
            password_hash=generate_password_hash(admin_password),
            role=Role.ADMIN.value
        ))

    status_names = {
        "new": "Новая",
        "in_progress": "В работе",
        "waiting": "Ожидает",
        "completed": "Выполнена",
        "rejected": "Отклонена"
    }

    priority_names = {
        "low": "Низкий",
        "normal": "Обычный",
        "high": "Высокий",
        "critical": "Критический"
    }

    role_names = {
        "user": "Пользователь",
        "specialist": "Специалист",
        "admin": "Администратор"
    }

    def current_user():
        return users.get_user_by_id(session.get("user_id"))

    @app.before_request
    def csrf_protection():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(32)

        if request.method == "POST":
            token = request.form.get("csrf_token", "")

            if not secrets.compare_digest(
                token, session["csrf_token"]
            ):
                abort(400)

    @app.context_processor
    def inject_context():
        user = current_user()

        return {
            "current_user": user,
            "status_names": status_names,
            "priority_names": priority_names,
            "role_names": role_names,
            "csrf_token": session.get("csrf_token"),
            "unread_count": (
                notifications.count_unread(user.id)
                if user else 0
            )
        }

    def login_required(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if current_user() is None:
                return redirect(url_for("login"))

            return func(*args, **kwargs)

        return wrapper

    def admin_required(func):
        @wraps(func)
        @login_required
        def wrapper(*args, **kwargs):
            if current_user().role != "admin":
                abort(403)

            return func(*args, **kwargs)

        return wrapper

    def visible_tickets():
        user = current_user()
        all_tickets = requests.list_requests()

        if user.role == "admin":
            return all_tickets

        return [
            ticket for ticket in all_tickets
            if ticket.author_id == user.id
            or ticket.executor_id == user.id
        ]

    def accessible_ticket(ticket_id):
        try:
            ticket = requests.get_request(ticket_id)
        except LookupError:
            abort(404)

        if ticket not in visible_tickets():
            abort(403)

        return ticket

    @app.route("/")
    @login_required
    def index():
        items = visible_tickets()

        summary = (
            reports.get_status_summary()
            if current_user().role == "admin"
            else reports._build_summary(items)
        )

        return render_template(
            "dashboard.html",
            summary=summary,
            tickets=sorted(
                items,
                key=lambda t: t.created_at,
                reverse=True
            )[:5]
        )

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            try:
                auth = AuthService(users)

                user = auth.login(
                    request.form.get("username", ""),
                    request.form.get("password", "")
                )

                session.clear()
                session["user_id"] = user.id
                session["csrf_token"] = secrets.token_hex(32)

                return redirect(url_for("index"))

            except PermissionError:
                flash("Неверный логин или пароль", "error")

        return render_template("login.html")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            try:
                password = request.form.get("password", "")
                confirmation = request.form.get("confirmation", "")

                if password != confirmation:
                    raise ValueError("Passwords do not match")

                username = request.form.get("username", "").strip()
                if username.casefold() == "admin":
                    raise ValueError("Reserved username")

                AuthService(users).register(username, password)

                flash("Регистрация выполнена", "success")
                return redirect(url_for("login"))

            except ValueError:
                flash(
                    "Проверьте логин, пароль и его подтверждение",
                    "error"
                )

        return render_template("register.html")

    @app.route("/logout", methods=["POST"])
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/tickets")
    @login_required
    def ticket_list():
        items = visible_tickets()
        search = request.args.get("search", "").strip().lower()
        status = request.args.get("status", "")
        priority = request.args.get("priority", "")

        if search:
            items = [
                t for t in items
                if search in t.title.lower()
                or search in t.description.lower()
            ]

        if status:
            items = [t for t in items if t.status.value == status]

        if priority:
            items = [t for t in items if t.priority == priority]

        return render_template(
            "tickets.html",
            tickets=items,
            search=search,
            selected_status=status,
            selected_priority=priority
        )

    @app.route("/tickets/create", methods=["GET", "POST"])
    @login_required
    def create_ticket():
        if request.method == "POST":
            try:
                ticket = requests.create_request(
                    title=request.form.get("title", ""),
                    description=request.form.get("description", ""),
                    author_id=current_user().id,
                    priority=request.form.get("priority", "normal")
                )

                flash("Заявка успешно создана", "success")

                return redirect(
                    url_for("ticket_detail", ticket_id=ticket.id)
                )

            except (ValueError, LookupError):
                flash("Проверьте данные заявки", "error")

        return render_template("create_ticket.html")

    @app.route("/tickets/<int:ticket_id>")
    @login_required
    def ticket_detail(ticket_id):
        ticket = accessible_ticket(ticket_id)

        executors = [
            user for user in users.list_users()
            if user.role in ("specialist", "admin")
        ]

        return render_template(
            "ticket_detail.html",
            ticket=ticket,
            executors=executors,
            can_change_status=(
                current_user().role == "admin"
                or current_user().id == ticket.executor_id
            )
        )

    @app.route(
        "/tickets/<int:ticket_id>/status",
        methods=["POST"]
    )
    @login_required
    def change_status(ticket_id):
        ticket = accessible_ticket(ticket_id)
        user = current_user()

        if user.role != "admin" and user.id != ticket.executor_id:
            abort(403)

        try:
            requests.change_status(
                ticket_id,
                Status(request.form.get("status", ""))
            )

            flash("Статус заявки обновлён", "success")

        except ValueError:
            flash("Недопустимый статус", "error")

        return redirect(
            url_for("ticket_detail", ticket_id=ticket_id)
        )

    @app.route(
        "/tickets/<int:ticket_id>/assign",
        methods=["POST"]
    )
    @admin_required
    def assign_executor(ticket_id):
        accessible_ticket(ticket_id)

        try:
            requests.assign_executor(
                ticket_id,
                int(request.form.get("executor_id", ""))
            )

            flash("Исполнитель назначен", "success")

        except (ValueError, LookupError, PermissionError):
            flash("Не удалось назначить исполнителя", "error")

        return redirect(
            url_for("ticket_detail", ticket_id=ticket_id)
        )

    @app.route(
        "/tickets/<int:ticket_id>/comment",
        methods=["POST"]
    )
    @login_required
    def add_comment(ticket_id):
        accessible_ticket(ticket_id)

        try:
            text = request.form.get("comment", "").strip()

            if not text:
                raise ValueError("Empty comment")

            requests.add_comment(
                ticket_id,
                f"{current_user().username}: {text}"
            )

            flash("Комментарий добавлен", "success")

        except ValueError:
            flash("Комментарий не может быть пустым", "error")

        return redirect(
            url_for("ticket_detail", ticket_id=ticket_id)
        )

    @app.route("/notifications")
    @login_required
    def notification_list():
        return render_template(
            "notifications.html",
            notifications=notifications.list_notifications(
                current_user().id
            )
        )

    @app.route("/notifications/read", methods=["POST"])
    @login_required
    def mark_notifications_read():
        notifications.mark_all_as_read(current_user().id)

        return redirect(url_for("notification_list"))

    @app.route("/reports")
    @admin_required
    def report_page():
        return render_template(
            "reports.html",
            summary=reports.get_status_summary(),
            executors=reports.get_executor_summary()
        )

    @app.route("/users")
    @admin_required
    def user_list():
        return render_template(
            "users.html",
            users=users.list_users()
        )

    @app.route("/users/<int:user_id>/role", methods=["POST"])
    @admin_required
    def change_role(user_id):
        user = users.get_user_by_id(user_id)

        if user is None:
            abort(404)

        role = request.form.get("role", "")

        if role not in role_names:
            abort(400)

        if user.id == current_user().id:
            flash("Нельзя изменить собственную роль", "error")
        else:
            user.role = role
            users.update_user(user)
            flash("Роль пользователя обновлена", "success")

        return redirect(url_for("user_list"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)

