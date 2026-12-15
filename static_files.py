from pathlib import Path

from constants import _404
from database import get_connection
from response import Response


STATIC_DIR = (Path(__file__).parent / "static").resolve()


def get_content_type(file_path):
    """Получает тип содержимого по расширению файла."""
    extension = file_path.suffix.lower()

    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT content_type
            FROM content_types
            WHERE extension = ?
            """,
            (extension,)
        ).fetchone()

        if row is None:
            return "application/octet-stream"

        return row["content_type"]

    finally:
        connection.close()


def get_response(path):
    """Возвращает файл из папки static."""
    # Убираем начало /static/ из адреса.
    relative_path = path[len("/static/"):]

    file_path = (STATIC_DIR / relative_path).resolve()

    # Файл должен находиться внутри static.
    if not file_path.is_relative_to(STATIC_DIR):
        return Response(
            body="Файл не найден",
            status=_404
        )

    if not file_path.is_file():
        return Response(
            body="Файл не найден",
            status=_404
        )

    try:
        body = file_path.read_bytes()
    except OSError:
        return Response(
            body="Не удалось прочитать файл",
            status=_404
        )

    content_type = get_content_type(file_path)

    return Response(
        body=body,
        headers=[
            ("Content-Type", content_type)
        ]
    )