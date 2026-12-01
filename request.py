def decode_value(value):
    """Декодирует значение, переданное браузером."""
    parts = value.replace("+", " ").split("%")

    result = parts[0].encode("utf-8")

    try:
        for part in parts[1:]:
            result += bytes([int(part[:2], 16)])
            result += part[2:].encode("utf-8")

        return result.decode("utf-8")

    except (ValueError, UnicodeDecodeError):
        return value

class Request:
    """Хранит данные запроса: метод, путь и query-параметры"""

    def __init__(self, environ):
        """Достает данные из environ и сохраняет в объект"""

        self.environ = environ
        self.method = environ.get("REQUEST_METHOD", "GET")
        self.path = environ.get("PATH_INFO", "/")

        # Получение данных после "?"
        query_string = environ.get("QUERY_STRING", "")

        # Превращение значения после "?" в словарь
        self.query = {}

        if query_string:
            for pair in query_string.split("&"):
                key, _, value = pair.partition("=")
                value = decode_value(value)

                if key not in self.query:
                    self.query[key] = []

                self.query[key].append(value)
        

    def get(self, key, default=None):
        """Возвращает первый query-параметр по имени"""

        values = self.query.get(key)

        if values: 
            return values[0]

        return default