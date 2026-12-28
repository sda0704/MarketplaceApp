import sqlite3
from pathlib import Path

DB_PATH = Path("shop.db")


def get_connection():
    """Открывает соединение с базой данных."""

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    # Проверка связей между таблицами.
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def init_db():
    """Создает таблицы и добавляет необходимые поля."""

    connection = get_connection()

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT
            );

            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                category_id INTEGER,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            );

            CREATE TABLE IF NOT EXISTS content_types (
                extension TEXT PRIMARY KEY,
                content_type TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            );
        
            CREATE TABLE IF NOT EXISTS cart_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity BETWEEN 1 AND 999),

                UNIQUE (user_id, product_id),

                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            );
               CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                customer_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                address TEXT NOT NULL,
                total_cents INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (user_id) REFERENCES users(id)
            );

                CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                price_cents INTEGER NOT NULL,
                quantity INTEGER NOT NULL,

                FOREIGN KEY (order_id) REFERENCES orders(id)
            );
        """)

        rows = connection.execute("PRAGMA table_info(products)").fetchall()

        columns = []

        for row in rows:
            columns.append(row["name"])

        # Добавляем поле только при его отсутствии.
        if "image_path" not in columns:
            connection.execute("""
                ALTER TABLE products
                ADD COLUMN image_path TEXT NOT NULL
                DEFAULT '/static/images/no-image.svg'
            """)

        rows = connection.execute(
            "PRAGMA table_info(users)"
        ).fetchall()

        columns = []

        for row in rows:
            columns.append(row["name"])

        if "is_admin" not in columns:
            connection.execute("""
                ALTER TABLE users
                ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0
            """)

        types = [
            (".css", "text/css; charset=utf-8"),
            (".jpg", "image/jpeg"),
            (".jpeg", "image/jpeg"),
            (".png", "image/png"),
            (".gif", "image/gif"),
            (".webp", "image/webp"),
            (".svg", "image/svg+xml"),
            (".js", "text/javascript; charset=utf-8"),
        ]

        connection.executemany(
            """
            INSERT OR IGNORE INTO content_types
                (extension, content_type)
            VALUES (?, ?)
            """,
            types,
        )

        connection.commit()

    finally:
        connection.close()


def seed_db():
    """Заполняет БД тестовыми записями."""

    connection = get_connection()

    # Считаем количество записей. Если их больше 0, значит записи уже созданы.
    products_count = connection.execute(
        "SELECT COUNT(*) FROM products"
    ).fetchone()[0]

    categories_count = connection.execute(
        "SELECT COUNT(*) FROM categories"
    ).fetchone()[0]

    if products_count > 0 or categories_count > 0:
        connection.close()
        return

    connection.executescript("""
        INSERT INTO categories (name, description) VALUES
        ('Электроника', 'Телефоны, ноутбуки, планшеты'),
        ('Книги', 'Художественная и учебная литература'),
        ('Одежда', 'Футболки, куртки, обувь');
     """)

    connection.executescript("""
        INSERT INTO products (name, description, price, category_id) VALUES
            ('Смартфон','Хороший телефон',30000, 1),
            ('Ноутбук','Мощный ноутбук',80000, 1),
            ('Наушники','Беспроводные',5000, 1),
            ('Роман "Война и мир"', 'Толстой, 4 тома',      1500, 2),
            ('Учебник Python','Для начинающих',2000, 2),
            ('Футболка','Хлопок, белая',1200, 3),
            ('Джинсы','Синие, классические',3500, 3),
            ('Куртка', 'Зимняя, тёплая',7000, 3);
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    """При запуске этого файла создаем таблицы и заполняем."""

    init_db()
    seed_db()
