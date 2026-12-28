from database import get_connection


def create(username, password):
    """Сохраняет пользователя и возвращает True при успехе."""
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO users (username, password)
            VALUES (?, ?)
            ON CONFLICT(username) DO NOTHING
            """,
            (username, password),
        )

        connection.commit()
        return cursor.rowcount == 1

    finally:
        connection.close()
        
def check_credentials(username, password):
    """Проверяет, есть ли пользователь с таким логином и паролем."""
    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT id
            FROM users
            WHERE username = ? AND password = ?
            """,
            (username, password),
        ).fetchone()

        return row is not None

    finally:
        connection.close()
        
def get_by_username(username):
    """Получает пользователя по логину."""
    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT id, username, is_admin
            FROM users
            WHERE username = ?
            """,
            (username,),
        ).fetchone()

    finally:
        connection.close()