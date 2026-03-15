"""Startup-level app tests."""

from app.main import create_app


def test_create_app_has_expected_title() -> None:
    app = create_app()
    assert app.title == "Find a Job Backend"

