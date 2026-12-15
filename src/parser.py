from pathlib import Path

from lark import Lark


GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")

parser = Lark.open(str(GRAMMAR_PATH), parser="lalr")


def parse(text):
    """Разбирает текст учебного конфигурационного языка."""
    return parser.parse(text)