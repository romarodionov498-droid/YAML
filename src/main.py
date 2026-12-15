import sys

import yaml
from lark.exceptions import UnexpectedInput, VisitError

from src.parser import convert


def main():
    """Преобразует входную конфигурацию в YAML."""
    try:
        text = sys.stdin.read()
        data = convert(text)
        result = yaml.safe_dump(
            data,
            allow_unicode=True,
            sort_keys=False,
        )
        sys.stdout.write(result)
    except UnexpectedInput as error:
        print(f"Синтаксическая ошибка: {error}", file=sys.stderr)
        return 1
    except VisitError as error:
        print(f"Ошибка: {error.orig_exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())