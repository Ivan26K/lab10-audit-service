def send_order_notification(order_id: int, message: str) -> bool:
    print(f"[RabbitMQ Event] Order #{order_id}: {message}")
    return True
