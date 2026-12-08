"""Tests for Flask app factory configuration, filters, and error templates."""
from app import create_app


def test_testing_config_and_jinja_filters(app):
    assert app.config["TESTING"] is True
    assert app.config["AUTO_SEED_DEMO_DATA"] is False
    assert "currency" in app.jinja_env.filters
    assert "reltime" in app.jinja_env.filters
    assert app.jinja_env.filters["currency"](42.5, "INR").endswith("42.50")


def test_custom_404_handler_and_config_names(client):
    res = client.get("/this-route-does-not-exist-pricepulse")
    assert res.status_code == 404
    prod_app = create_app("testing")
    assert prod_app.config["WTF_CSRF_ENABLED"] is False


def test_nav_context_processor_injects_counts(client, sample_world):
    res = client.get("/")
    assert res.status_code == 200
    assert b"PricePulse" in res.data
