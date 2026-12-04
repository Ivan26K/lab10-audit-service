"""Контрольована симуляція INC-001: брокер RabbitMQ недоступний.

Запуск:  python scripts/simulate_incident.py [кількість_подій]
Сценарій: RABBITMQ_URL вказує на порт, де брокер не слухає (імітація `docker compose stop rabbitmq`).
Перевіряємо, чи модуль notifications чесно повідомляє про невдачу доставки.

Exit code 1 (FAIL): модуль повернув True для подій, які брокер фізично не міг прийняти (тиха втрата).
Exit code 0 (PASS): кожна недоставлена подія виявлена (False + лічильник помилок).
"""
import datetime as dt
import os
import socket
import sys
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["RABBITMQ_URL"] = "amqp://guest:guest@127.0.0.1:5999/"  # брокер "вимкнено"

from src.core import notifications  # noqa: E402


def utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")[:-4] + "Z"


def broker_reachable(url: str) -> bool:
    u = urlparse(url)
    try:
        with socket.create_connection((u.hostname, u.port or 5672), timeout=0.5):
            return True
    except OSError:
        return False


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 37
    url = os.environ["RABBITMQ_URL"]
    print(f"{utc()} [SIM] broker {url} reachable={broker_reachable(url)}")
    reported_ok = silent_lost = detected = 0
    for order_id in range(1, n + 1):
        ok = notifications.send_order_notification(order_id, "order.created")
        if ok:
            reported_ok += 1
            if not broker_reachable(url):
                silent_lost += 1
        else:
            detected += 1
    print(f"{utc()} [SIM] events={n} reported_ok={reported_ok} detected_failures={detected} silent_lost={silent_lost}")
    if silent_lost:
        print(f"{utc()} [SIM] RESULT=FAIL: {silent_lost} подій втрачено без жодного сигналу")
        return 1
    print(f"{utc()} [SIM] RESULT=PASS: усі збої доставки виявлено")
    return 0


if __name__ == "__main__":
    sys.exit(main())
