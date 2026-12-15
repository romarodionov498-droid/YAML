from lark import Transformer


class ConfigTransformer(Transformer):
    """Преобразует синтаксическое дерево в данные Python."""

    def __init__(self):
        """Создаёт хранилище констант."""
        super().__init__()
        self.constants = {}

    def start(self, items):
        """Возвращает основное значение конфигурации."""
        return items[-1]

    def number(self, items):
        """Преобразует текст в целое число."""
        return int(items[0])

    def array(self, items):
        """Формирует список значений."""
        return list(items)

    def pair(self, items):
        """Формирует пару из имени и значения."""
        return str(items[0]), items[1]

    def dictionary(self, items):
        """Формирует словарь из пар."""
        return dict(item for item in items if item is not None)

    def declaration(self, items):
        """Сохраняет значение объявленной константы."""
        name, value = items
        if name in self.constants:
            raise ValueError(f"Константа {name} уже объявлена")
        self.constants[name] = value

    def constant(self, items):
        """Возвращает значение константы по имени."""
        name = items[0]
        if name not in self.constants:
            raise ValueError(f"Константа {name} не объявлена")
        return self.constants[name]

    def expression(self, items):
        """Вычисляет константное выражение."""
        operation, left, right = items

        if operation == "concat":
            return self.concatenate(left, right)

        if not isinstance(left, int) or not isinstance(right, int):
            raise ValueError("Операнды должны быть числами")

        if operation == "+":
            return left + right

        return left - right

    def concatenate(self, left, right):
        """Объединяет два массива."""
        if not isinstance(left, list) or not isinstance(right, list):
            raise ValueError("Аргументы concat должны быть массивами")
        return left + right