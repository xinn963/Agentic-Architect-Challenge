import re

from decimal import Decimal


def calculate(operation, left, right):

    def parse_number(value):

        if not isinstance(value, str):
            raise ValueError("Number must be a string")

        if not re.fullmatch(
            r"[+-]?\d{1,12}(?:\.\d{1,8})?", value
        ):
            raise ValueError("Invalid number")

        return Decimal(value)

    a = parse_number(left)
    b = parse_number(right)

    if operation == "add":
        result = a + b
        symbol = "+"

    elif operation == "subtract":
        result = a - b
        symbol = "-"

    elif operation == "multiply":
        result = a * b
        symbol = "*"

    elif operation == "divide":

        if b == 0:
            raise ValueError("Cannot divide by zero")

        result = a / b
        symbol = "/"

    else:
        raise ValueError("Unsupported operation")

    formatted = format(result, "f")

    if "." in formatted:
        formatted = formatted.rstrip("0").rstrip(".")

    return f"{a} {symbol} {b} = {formatted}"