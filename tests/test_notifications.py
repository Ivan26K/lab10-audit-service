"""Регресійний тест INC-001 / CAPA-1: недоступний брокер не можна маскувати як успіх."""
import socket

from src.core import notifications


def test_returns_false_when_broker_unreachable(monkeypatch):
    monkeypatch.setenv("RABBITMQ_URL", "amqp://guest:guest@127.0.0.1:5999/")
    before = dict(notifications.METRICS)
    assert notifications.send_order_notification(1, "order.created") is False
    assert notifications.METRICS["failures"] == before["failures"] + 1


def test_returns_true_when_broker_reachable(monkeypatch):
    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    port = server.getsockname()[1]
    monkeypatch.setenv("RABBITMQ_URL", f"amqp://guest:guest@127.0.0.1:{port}/")
    try:
        assert notifications.send_order_notification(2, "order.created") is True
    finally:
        server.close()
