from uuid import uuid4

import pytest
import requests
from playwright.sync_api import expect


@pytest.fixture
def base_url(fastapi_server: str) -> str:
    return fastapi_server.rstrip("/")


def make_user(**overrides) -> dict:
    suffix = uuid4().hex[:10]
    data = {
        "first_name": "Test",
        "last_name": "User",
        "email": f"e2e_{suffix}@example.com",
        "username": f"e2e_{suffix}",
        "password": "SecurePass123!",
        "confirm_password": "SecurePass123!",
    }
    data.update(overrides)
    return data


def api_register(base_url: str, user: dict) -> None:
    r = requests.post(f"{base_url}/auth/register", json=user)
    assert r.status_code == 201, r.text


def submit_register(page, base_url: str, user: dict) -> None:
    page.goto(f"{base_url}/register")
    for field in ("username", "email", "first_name", "last_name", "password", "confirm_password"):
        page.fill(f"#{field}", user[field])
    page.click("#registrationForm button[type=submit]")


def submit_login(page, base_url: str, username: str, password: str) -> None:
    page.goto(f"{base_url}/login")
    page.fill("#username", username)
    page.fill("#password", password)
    page.click("#loginForm button[type=submit]")


def stored_token(page):
    return page.evaluate("localStorage.getItem('access_token')")


# ---------------------------------------------------------------------------
# Positive
# ---------------------------------------------------------------------------
def test_register_with_valid_data_shows_success(page, base_url):
    submit_register(page, base_url, make_user())
    expect(page.locator("#successMessage")).to_contain_text("Registration successful")
    expect(page.locator("#errorMessage")).to_have_text("")
    page.wait_for_url(f"{base_url}/login")          # page redirects to login after 2 seconds


def test_login_with_correct_credentials_stores_token(page, base_url):
    user = make_user()
    api_register(base_url, user)
    submit_login(page, base_url, user["username"], user["password"])
    expect(page.locator("#successMessage")).to_contain_text("Login successful")
    page.wait_for_url(f"{base_url}/dashboard")      # redirects after 1 second
    assert stored_token(page)
    expect(page.locator("#userWelcome")).to_have_text(f"Welcome, {user['username']}!")


def test_login_with_email_also_works(page, base_url):
    user = make_user()
    api_register(base_url, user)
    submit_login(page, base_url, user["email"], user["password"])
    page.wait_for_url(f"{base_url}/dashboard")
    assert stored_token(page)


# ---------------------------------------------------------------------------
# Negative: registration
# ---------------------------------------------------------------------------
def test_register_short_password_shows_client_error(page, base_url):
    user = make_user(password="Ab1!", confirm_password="Ab1!")
    submit_register(page, base_url, user)
    expect(page.locator("#errorMessage")).to_contain_text("at least 8 characters")
    expect(page.locator("#successMessage")).to_have_text("")


def test_register_password_without_special_character_shows_error(page, base_url):
    user = make_user(password="SecurePass123", confirm_password="SecurePass123")
    submit_register(page, base_url, user)
    expect(page.locator("#errorMessage")).to_contain_text("special character")
    expect(page.locator("#successMessage")).to_have_text("")


def test_register_mismatched_passwords_shows_error(page, base_url):
    submit_register(page, base_url, make_user(confirm_password="Different123!"))
    expect(page.locator("#errorMessage")).to_contain_text("do not match")


def test_register_duplicate_shows_server_error(page, base_url):
    first = make_user()
    api_register(base_url, first)
    submit_register(page, base_url, make_user(email=first["email"]))      # server returns 400
    expect(page.locator("#errorMessage")).to_contain_text("already exists")
    expect(page.locator("#successMessage")).to_have_text("")


def test_register_invalid_email_blocked_by_browser(page, base_url):
    submit_register(page, base_url, make_user(email="not-an-email"))
    assert page.evaluate("document.getElementById('email').validity.typeMismatch")
    expect(page).to_have_url(f"{base_url}/register")
    expect(page.locator("#successMessage")).to_have_text("")


# ---------------------------------------------------------------------------
# Negative: login
# ---------------------------------------------------------------------------
def test_login_wrong_password_shows_invalid_credentials(page, base_url):
    user = make_user()
    api_register(base_url, user)
    submit_login(page, base_url, user["username"], "WrongPass123!")      # server returns 401
    expect(page.locator("#errorMessage")).to_contain_text("Invalid username or password")
    assert stored_token(page) is None
    expect(page).to_have_url(f"{base_url}/login")


def test_login_unknown_user_shows_invalid_credentials(page, base_url):
    submit_login(page, base_url, "nobody_here_123", "SecurePass123!")
    expect(page.locator("#errorMessage")).to_contain_text("Invalid username or password")
    assert stored_token(page) is None