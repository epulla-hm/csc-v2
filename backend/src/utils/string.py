import re


def convert_to_snake_case(input_string) -> str:
    """ """
    # Lowercase the input and replace non-alphanumeric characters with a space
    output = re.sub(r"[^a-zA-Z0-9\s]", " ", input_string).lower()
    output = re.sub(r"[\s\-]+", "_", output)
    return output.strip("_")


def number_to_currency(value, thousand_sep=",", decimal_sep="."):
    """
    Converts a decimal value to a formatted string with thousand and decimal separators.

    Args:
        value (float): The decimal value to format.
        thousand_sep (str): The thousand separator (default is ',').
        decimal_sep (str): The decimal separator (default is '.').

    Returns:
        str: The formatted decimal string.
    """
    # Format with the default separators (',', '.')
    formatted = f"{value:,.2f}"

    # Replace the default separators with the specified ones
    if thousand_sep != "," or decimal_sep != ".":
        formatted = (
            formatted.replace(",", "_")
            .replace(".", decimal_sep)
            .replace("_", thousand_sep)
        )

    return formatted
