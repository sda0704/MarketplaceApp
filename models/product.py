from database import get_connection;


def get_order_by(sort):
    """Возвращает порядок сортировки."""
    orders = {
        "price_asc": "price ASC, id ASC",
        "price_desc": "price DESC, id ASC",
        "name_asc": "name ASC, id ASC",
        "name_desc": "name DESC, id ASC"
    }

    return orders.get(sort, "id ASC")

def get_all(sort="default"):
    """Получает все товары с выбранной сортировкой."""
    connection = get_connection()
    order_by = get_order_by(sort)

    try:
        return connection.execute(
            f"""
            SELECT id, name, description, price, category_id, image_path
            FROM products
            ORDER BY {order_by}
            """
        ).fetchall()
    finally:
        connection.close()

def get_by_id(product_id):
    """Получает товар по Id. Возвращает None, если товар не найден"""
    connection = get_connection()
    
    try:
        return connection.execute(
               """
            SELECT id, name, description, price, category_id, image_path
            FROM products
            WHERE id = ?
            """,
            (product_id,),
        ).fetchone()
    finally:
        connection.close()
        
def get_by_category(category_id, sort="default"):
    """Получает товары категории с выбранной сортировкой."""
    connection = get_connection()
    order_by = get_order_by(sort)

    try:
        return connection.execute(
            f"""
            SELECT id, name, description, price, category_id, image_path
            FROM products
            WHERE category_id = ?
            ORDER BY {order_by}
            """,
            (category_id,),
        ).fetchall()
    finally:
        connection.close()
        
        
def create(name, description, price, category_id, image_path):
    """Добавляет товар."""
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO products (
                name,
                description,
                price,
                category_id,
                image_path
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                name,
                description,
                price,
                category_id,
                image_path,
            ),
        )

        connection.commit()

    finally:
        connection.close()


def update(
    product_id,
    name,
    description,
    price,
    category_id,
    image_path,
):
    """Изменяет товар."""
    connection = get_connection()

    try:
        connection.execute(
            """
            UPDATE products
            SET
                name = ?,
                description = ?,
                price = ?,
                category_id = ?,
                image_path = ?
            WHERE id = ?
            """,
            (
                name,
                description,
                price,
                category_id,
                image_path,
                product_id,
            ),
        )

        connection.commit()

    finally:
        connection.close()


def delete(product_id):
    """Удаляет товар и его записи в корзинах."""
    connection = get_connection()

    try:
        connection.execute(
            """
            DELETE FROM cart_items
            WHERE product_id = ?
            """,
            (product_id,),
        )

        connection.execute(
            """
            DELETE FROM products
            WHERE id = ?
            """,
            (product_id,),
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
        
        
