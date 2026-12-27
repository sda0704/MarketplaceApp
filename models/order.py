from database import get_connection


def create(user_id, customer_name, phone, address):
    """Создаёт заказ из корзины и очищает её."""
    connection = get_connection()

    try:
        # Начинаем одну общую операцию с базой.
        connection.execute("BEGIN IMMEDIATE")

        items = connection.execute(
            """
            SELECT
                p.id AS product_id,
                p.name,
                p.price,
                c.quantity
            FROM cart_items AS c
            JOIN products AS p ON p.id = c.product_id
            WHERE c.user_id = ?
            ORDER BY c.id
            """,
            (user_id,),
        ).fetchall()

        if not items:
            connection.rollback()
            return None

        total_cents = 0

        for item in items:
            price_cents = round(item["price"] * 100)
            total_cents += price_cents * item["quantity"]

        cursor = connection.execute(
            """
            INSERT INTO orders (
                user_id,
                customer_name,
                phone,
                address,
                total_cents
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                customer_name,
                phone,
                address,
                total_cents,
            ),
        )

        order_id = cursor.lastrowid

        for item in items:
            price_cents = round(item["price"] * 100)

            connection.execute(
                """
                INSERT INTO order_items (
                    order_id,
                    product_id,
                    product_name,
                    price_cents,
                    quantity
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    item["product_id"],
                    item["name"],
                    price_cents,
                    item["quantity"],
                ),
            )

        connection.execute(
            """
            DELETE FROM cart_items
            WHERE user_id = ?
            """,
            (user_id,),
        )

        connection.commit()

        return order_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_by_id(order_id, user_id):
    """Получает заказ, принадлежащий пользователю."""
    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT
                id,
                customer_name,
                phone,
                address,
                total_cents,
                created_at
            FROM orders
            WHERE id = ? AND user_id = ?
            """,
            (order_id, user_id),
        ).fetchone()

    finally:
        connection.close()
        
def get_all(user_id):
    """Получает заказы пользователя: сначала новые."""
    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT id, total_cents, created_at
            FROM orders
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,),
        ).fetchall()

    finally:
        connection.close()


def get_items(order_id, user_id):
    """Получает состав заказа, принадлежащего пользователю."""
    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT
                i.product_name,
                i.price_cents,
                i.quantity
            FROM order_items AS i
            JOIN orders AS o ON o.id = i.order_id
            WHERE o.id = ? AND o.user_id = ?
            ORDER BY i.id
            """,
            (order_id, user_id),
        ).fetchall()

    finally:
        connection.close()