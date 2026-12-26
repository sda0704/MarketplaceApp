from database import get_connection


def get_all(user_id):
    """Получает товары корзины пользователя."""
    connection = get_connection()

    try:
        return connection.execute(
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

    finally:
        connection.close()


def add(user_id, product_id):
    """Добавляет товар или увеличивает его количество."""
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO cart_items (user_id, product_id, quantity)
            VALUES (?, ?, 1)

            ON CONFLICT(user_id, product_id)
            DO UPDATE SET quantity = MIN(cart_items.quantity + 1, 999)
            """,
            (user_id, product_id),
        )

        connection.commit()

    finally:
        connection.close()


def update_quantity(user_id, product_id, quantity):
    """Меняет количество товара в корзине."""
    connection = get_connection()

    try:
        connection.execute(
            """
            UPDATE cart_items
            SET quantity = ?
            WHERE user_id = ? AND product_id = ?
            """,
            (quantity, user_id, product_id),
        )

        connection.commit()

    finally:
        connection.close()


def remove(user_id, product_id):
    """Удаляет товар из корзины пользователя."""
    connection = get_connection()

    try:
        connection.execute(
            """
            DELETE FROM cart_items
            WHERE user_id = ? AND product_id = ?
            """,
            (user_id, product_id),
        )

        connection.commit()

    finally:
        connection.close()
        
def get_count(user_id):
    """Получает общее количество товаров в корзине."""
    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT COALESCE(SUM(quantity), 0)
            FROM cart_items
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

        return row[0]

    finally:
        connection.close()