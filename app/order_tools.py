
ORDERS = {
    "ORD12345": {
        "order_id": "ORD12345",
        "status": "Shipped",
        "product": "Laptop",
    },
    "ORD23456": {
        "order_id": "ORD23456",
        "status": "Processing",
        "product": "Keyboard",
    },
    "ORD34567": {
        "order_id": "ORD34567",
        "status": "Delivered",
        "product": "Monitor",
    },
}


def get_order_status(order_id: str) -> dict:
    """
    Retrieve the current status of a customer order.

    Args:
        order_id: Customer order ID, e.g. ORD12345.

    Returns:
        Dictionary containing order details or an error.
    """

    if not order_id:
        return {
            "success": False,
            "error": "ORDER_ID_REQUIRED",
        }

    order_id = order_id.strip().upper()

    if not order_id.startswith("ORD") or not order_id[3:].isdigit() or len(order_id) != 8:
        return {
            "success": False,
            "error": "INVALID_ORDER_ID",
        }

    order = ORDERS.get(order_id)

    if not order:
        return {
            "success": False,
            "error": "ORDER_NOT_FOUND",
        }

    return {
        "success": True,
        "data": order,
    }
