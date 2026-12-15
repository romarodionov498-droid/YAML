from lark import Transformer


class ConfigTransformer(Transformer):
    """Преобразует синтаксическое дерево в данные Python."""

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