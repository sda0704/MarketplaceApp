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

def parse_params(text):
    """Разбирает строку вида username=ivan&city=Москва."""
    params = {}

    if text:
        for pair in text.split("&"):
            key, _, value = pair.partition("=")

            if key not in params:
                params[key] = []

            params[key].append(decode_value(value))

    return params

class Request:
    """Хранит данные запроса: метод, путь и query-параметры"""

    def __init__(self, environ):
        """Достает данные из environ и сохраняет в объект"""

        self.environ = environ
        self.method = environ.get("REQUEST_METHOD", "GET")
        self.path = environ.get("PATH_INFO", "/")

        # Получение данных после "?"
        query_string = environ.get("QUERY_STRING", "")

        self.query = parse_params(query_string)
        self.form = self.read_form()
        

    def get(self, key, default=None):
        """Возвращает первый query-параметр по имени"""

        values = self.query.get(key)

        if values: 
            return values[0]

        return default
    
    def read_form(self):
        """Читает данные обычной HTML-формы из тела POST."""
        if self.method != "POST":
            return {}

        content_type = self.environ.get("CONTENT_TYPE", "")
        content_type = content_type.split(";")[0].strip().lower()

        if content_type != "application/x-www-form-urlencoded":
            return {}

        try:
            length = int(self.environ.get("CONTENT_LENGTH") or "0")
        except ValueError:
            return {}

        if length <= 0 or length > 16_384:
            return {}

        body = self.environ["wsgi.input"].read(length)

        try:
            text = body.decode("utf-8")
        except UnicodeDecodeError:
            return {}

        return parse_params(text)

    def post(self, key, default=None):
        """Получает первое значение поля формы."""
        values = self.form.get(key)

        if values:
            return values[0]

        return default