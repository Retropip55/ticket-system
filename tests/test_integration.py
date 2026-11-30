import importlib
import pytest

from backend.data_access.sqlite_repositories import (
    SQLiteUserRepository,
    SQLiteTicketRepository
)

from backend.notifications.sqlite_service import (
    SQLiteNotificationService
)


@pytest.fixture
def application(tmp_path, monkeypatch):
    db = tmp_path / "integration.db"

    monkeypatch.delenv(
        "TICKET_ADMIN_PASSWORD",
        raising=False
    )

    module = importlib.import_module("app")

    monkeypatch.setattr(
        module,
        "SQLiteUserRepository",
        lambda: SQLiteUserRepository(db)
    )

    monkeypatch.setattr(
        module,
        "SQLiteTicketRepository",
        lambda: SQLiteTicketRepository(db)
    )

    monkeypatch.setattr(
        module,
        "SQLiteNotificationService",
        lambda: SQLiteNotificationService(db)
    )

    monkeypatch.setenv(
        "TICKET_ADMIN_PASSWORD",
        "IntegrationTest123"
    )

    app = module.create_app()
    app.config["TESTING"] = True

    return app


@pytest.fixture
def client(application):
    return application.test_client()


def post(client, url, data):
    with client.session_transaction() as session:
        token = session.get("csrf_token")

    if token is None:
        client.get("/login")

        with client.session_transaction() as session:
            token = session["csrf_token"]

    data = dict(data)
    data["csrf_token"] = token

    return client.post(url, data=data)


def register(client, username):
    return post(
        client,
        "/register",
        {
            "username": username,
            "password": "EmployeeTest123",
            "confirmation": "EmployeeTest123"
        }
    )


def login(client, username, password="EmployeeTest123"):
    return post(
        client,
        "/login",
        {
            "username": username,
            "password": password
        }
    )


def logout(client):
    return post(client, "/logout", {})


def create_ticket(client):
    return post(
        client,
        "/tickets/create",
        {
            "title": "Integration test ticket",
            "description": "Testing system integration",
            "priority": "high"
        }
    )


def test_login_page(client):
    assert client.get("/login").status_code == 200


def test_register_page(client):
    assert client.get("/register").status_code == 200


def test_guest_redirect(client):
    assert client.get("/").status_code == 302


def test_registration(client):
    assert register(client, "employee").status_code == 302


def test_login(client):
    register(client, "employee")

    assert login(client, "employee").status_code == 302
    assert client.get("/").status_code == 200


def test_invalid_password(client):
    register(client, "employee")

    response = login(client, "employee", "wrong_password")

    assert response.status_code == 200

    with client.session_transaction() as session:
        assert "user_id" not in session


def test_logout(client):
    register(client, "employee")
    login(client, "employee")
    logout(client)

    assert client.get("/").status_code == 302


def test_csrf_protection(client):
    response = client.post(
        "/login",
        data={
            "username": "employee",
            "password": "password"
        }
    )

    assert response.status_code == 400


def test_dashboard(client):
    register(client, "employee")
    login(client, "employee")

    assert client.get("/").status_code == 200


def test_ticket_list(client):
    register(client, "employee")
    login(client, "employee")

    assert client.get("/tickets").status_code == 200


def test_create_ticket(client):
    register(client, "employee")
    login(client, "employee")

    response = create_ticket(client)

    assert response.status_code == 302
    assert client.get(response.headers["Location"]).status_code == 200


def test_add_comment(client):
    register(client, "employee")
    login(client, "employee")
    response = create_ticket(client)

    url = response.headers["Location"]

    response = post(
        client,
        url + "/comment",
        {"comment": "Integration comment"}
    )

    assert response.status_code == 302

    page = client.get(url)

    assert b"Integration comment" in page.data


def test_user_cannot_access_admin(client):
    register(client, "employee")
    login(client, "employee")

    assert client.get("/users").status_code == 403
    assert client.get("/reports").status_code == 403


def test_admin_access(client):
    login(client, "admin", "IntegrationTest123")

    assert client.get("/users").status_code == 200
    assert client.get("/reports").status_code == 200


def test_notifications_page(client):
    register(client, "employee")
    login(client, "employee")

    assert client.get("/notifications").status_code == 200


def test_ticket_access_isolation(client):
    register(client, "employee")
    register(client, "outsider")

    login(client, "employee")

    response = create_ticket(client)
    url = response.headers["Location"]

    logout(client)
    login(client, "outsider")

    assert client.get(url).status_code == 403


def test_user_cannot_change_status(client):
    register(client, "employee")
    login(client, "employee")

    response = create_ticket(client)
    url = response.headers["Location"]

    response = post(
        client,
        url + "/status",
        {"status": "completed"}
    )

    assert response.status_code == 403


def test_full_ticket_lifecycle(client):
    register(client, "employee")
    register(client, "specialist")

    login(client, "employee")

    response = create_ticket(client)
    url = response.headers["Location"]

    logout(client)
    login(client, "admin", "IntegrationTest123")

    response = post(
        client,
        "/users/3/role",
        {"role": "specialist"}
    )

    assert response.status_code == 302

    response = post(
        client,
        url + "/assign",
        {"executor_id": 3}
    )

    assert response.status_code == 302

    logout(client)
    login(client, "specialist")

    assert client.get(url).status_code == 200

    response = post(
        client,
        url + "/status",
        {"status": "in_progress"}
    )

    assert response.status_code == 302

    response = post(
        client,
        url + "/comment",
        {"comment": "Problem resolved"}
    )

    assert response.status_code == 302

    response = post(
        client,
        url + "/status",
        {"status": "completed"}
    )

    assert response.status_code == 302

    logout(client)
    login(client, "employee")

    page = client.get(url)

    assert page.status_code == 200
    assert b"Problem resolved" in page.data
    assert "Выполнена".encode("utf-8") in page.data

    page = client.get("/notifications")

    assert page.status_code == 200
    assert "Выполнена".encode("utf-8") in page.data
