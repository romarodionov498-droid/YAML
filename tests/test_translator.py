import subprocess
import sys
import unittest

import yaml
from lark.exceptions import UnexpectedInput, VisitError

from src.parser import convert


class TestTranslator(unittest.TestCase):
    """Проверяет конструкции конфигурационного языка."""

    def test_number(self):
        """Проверяет преобразование числа."""
        self.assertEqual(convert("123"), 123)

    def test_comment(self):
        """Проверяет многострочный комментарий."""
        text = "=begin\nComment\n=cut\n123"
        self.assertEqual(convert(text), 123)

    def test_array(self):
        """Проверяет преобразование массива."""
        self.assertEqual(convert("{ 1. 2. 3. }"), [1, 2, 3])

    def test_dictionary(self):
        """Проверяет преобразование словаря."""
        text = "([ Port : 8080, RAM : 16 ])"
        self.assertEqual(convert(text), {"Port": 8080, "RAM": 16})

    def test_empty_array(self):
        """Проверяет пустой массив."""
        self.assertEqual(convert("{ }"), [])

    def test_empty_dictionary(self):
        """Проверяет пустой словарь."""
        self.assertEqual(convert("([ ])"), {})

    def test_nested_arrays(self):
        """Проверяет вложенные массивы."""
        text = "{ { 1. 2. }. { 3. 4. }. }"
        self.assertEqual(convert(text), [[1, 2], [3, 4]])

    def test_nested_dictionaries(self):
        """Проверяет вложенные словари."""
        text = "([ Server : ([ Port : 8080 ]) ])"
        self.assertEqual(convert(text), {"Server": {"Port": 8080}})

    def test_array_in_dictionary(self):
        """Проверяет массив внутри словаря."""
        text = "([ Numbers : { 1. 2. } ])"
        self.assertEqual(convert(text), {"Numbers": [1, 2]})

    def test_dictionary_in_array(self):
        """Проверяет словарь внутри массива."""
        text = "{ ([ Age : 20 ]). }"
        self.assertEqual(convert(text), [{"Age": 20}])

    def test_name(self):
        """Проверяет допустимые имена."""
        text = "([ _name1 : 10, Name2 : 20 ])"
        self.assertEqual(convert(text), {"_name1": 10, "Name2": 20})

    def test_addition(self):
        """Проверяет сложение."""
        self.assertEqual(convert("^(+ 10 5)"), 15)

    def test_subtraction(self):
        """Проверяет вычитание."""
        self.assertEqual(convert("^(- 10 5)"), 5)

    def test_negative_result(self):
        """Проверяет отрицательный результат вычитания."""
        self.assertEqual(convert("^(- 5 10)"), -5)

    def test_concat(self):
        """Проверяет объединение массивов."""
        text = "^(concat { 1. 2. } { 3. 4. })"
        self.assertEqual(convert(text), [1, 2, 3, 4])

    def test_constant(self):
        """Проверяет объявление и использование константы."""
        text = "var Price 100 ^(+ Price 20)"
        self.assertEqual(convert(text), 120)

    def test_multiple_constants(self):
        """Проверяет использование нескольких констант."""
        text = "var A 10 var B 20 ^(+ A B)"
        self.assertEqual(convert(text), 30)

    def test_constant_expression(self):
        """Проверяет вычисление при объявлении константы."""
        text = "var A ^(+ 10 5) ^(- A 3)"
        self.assertEqual(convert(text), 12)

    def test_array_constants(self):
        """Проверяет объединение константных массивов."""
        text = "var A { 1. 2. } var B { 3. 4. } ^(concat A B)"
        self.assertEqual(convert(text), [1, 2, 3, 4])

    def test_nested_expressions(self):
        """Проверяет вложенные выражения."""
        self.assertEqual(convert("^(+ 10 ^(- 8 3))"), 15)

    def test_expressions_in_array(self):
        """Проверяет выражения внутри массива."""
        text = "{ ^(+ 1 2). ^(- 10 5). }"
        self.assertEqual(convert(text), [3, 5])

    def test_expression_in_dictionary(self):
        """Проверяет выражение внутри словаря."""
        text = "var Base 16 ([ RAM : ^(+ Base 16) ])"
        self.assertEqual(convert(text), {"RAM": 32})

    def test_invalid_array(self):
        """Проверяет ошибку синтаксиса массива."""
        with self.assertRaises(UnexpectedInput):
            convert("{ 10. 20.")

    def test_invalid_dictionary(self):
        """Проверяет ошибку синтаксиса словаря."""
        with self.assertRaises(UnexpectedInput):
            convert("([ Port 8080 ])")

    def test_invalid_name(self):
        """Проверяет недопустимое имя."""
        with self.assertRaises(UnexpectedInput):
            convert("([ port : 8080 ])")

    def test_invalid_number(self):
        """Проверяет недопустимый формат числа."""
        with self.assertRaises(UnexpectedInput):
            convert("1.5")

    def test_invalid_comment(self):
        """Проверяет незакрытый комментарий."""
        with self.assertRaises(UnexpectedInput):
            convert("=begin Comment")

    def test_undefined_constant(self):
        """Проверяет необъявленную константу."""
        with self.assertRaises(VisitError):
            convert("^(+ Unknown 10)")

    def test_duplicate_constant(self):
        """Проверяет повторное объявление константы."""
        with self.assertRaises(VisitError):
            convert("var A 10 var A 20 ^(+ A 1)")

    def test_invalid_addition(self):
        """Проверяет недопустимые операнды сложения."""
        with self.assertRaises(VisitError):
            convert("^(+ 10 { 1. 2. })")

    def test_invalid_concat(self):
        """Проверяет недопустимые аргументы concat."""
        with self.assertRaises(VisitError):
            convert("^(concat 10 20)")


class TestCLI(unittest.TestCase):
    """Проверяет работу инструмента командной строки."""

    def run_translator(self, text):
        """Запускает транслятор с заданным входным текстом."""
        return subprocess.run(
            [sys.executable, "-m", "src.main"],
            input=text,
            capture_output=True,
            text=True,
        )

    def test_yaml_output(self):
        """Проверяет вывод в формате YAML."""
        result = self.run_translator("([ Port : 8080 ])")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(yaml.safe_load(result.stdout), {"Port": 8080})
        self.assertEqual(result.stderr, "")

    def test_syntax_error(self):
        """Проверяет сообщение о синтаксической ошибке."""
        result = self.run_translator("{ 10. 20.")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("Синтаксическая ошибка", result.stderr)

    def test_constant_error(self):
        """Проверяет сообщение об ошибке вычисления."""
        result = self.run_translator("^(+ Unknown 10)")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("Константа Unknown не объявлена", result.stderr)


if __name__ == "__main__":
    unittest.main()