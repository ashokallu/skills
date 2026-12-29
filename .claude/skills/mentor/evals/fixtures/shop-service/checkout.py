"""Take an order now, and email its receipt a little later."""

from collections import deque

MAX_TRIES = 5

orders = {}
receipts = deque()  # (order ID, number of this try)


def place_order(order_id, email):
    orders[order_id] = email
    receipts.append((order_id, 1))
    return "order placed"


def send_next_receipt(send):
    """The worker calls this again and again. `send` calls the email provider."""
    order_id, attempt = receipts.popleft()
    try:
        send(orders[order_id], order_id)
    except TimeoutError:
        if attempt == MAX_TRIES:
            return "gave up"
        receipts.append((order_id, attempt + 1))
        return "will try again"
    return "sent"
