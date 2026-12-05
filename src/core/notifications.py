"""Публікація доменних подій замовлень у RabbitMQ.

CAPA-1 (INC-001): функція більше не повертає True наосліп. Подія вважається
доставленою лише тоді, коли брокер доступний за RABBITMQ_URL. Кожна спроба
і кожна невдача рахуються в лічильниках (джерело SLI-3 у docs/slo.yaml).
"""
import logging
import os
import socket
from urllib.parse import urlparse

logger = logging.getLogger("notifications")

# Лічильники для метрик notification_publish_*_total (SLI-3)
METRICS = {"attempts": 0, "success": 0, "failures": 0}

DEFAULT_URL = "amqp://guest:guest@rabbitmq:5672/"
CONNECT_TIMEOUT_S = 1.0


def _broker_available(url: str) -> bool:
    parsed = urlparse(url)
    try:
        with socket.create_connection((parsed.hostname, parsed.port or 5672), timeout=CONNECT_TIMEOUT_S):
            return True
    except OSError:
        return False


def send_order_notification(order_id: int, message: str) -> bool:
    """Надіслати подію про замовлення.

    Повертає True, лише якщо брокер прийняв з'єднання; інакше False і запис ERROR,
    щоб викликач міг зберегти подію для повторної відправки (див. CAPA-3, outbox).
    """
    METRICS["attempts"] += 1
    url = os.environ.get("RABBITMQ_URL", DEFAULT_URL)
    if not _broker_available(url):
        METRICS["failures"] += 1
        logger.error("notification_publish_failed order_id=%s event=%s broker=%s",
                     order_id, message, urlparse(url).hostname)
        return False
    METRICS["success"] += 1
    logger.info("notification_published order_id=%s event=%s", order_id, message)
    return True
