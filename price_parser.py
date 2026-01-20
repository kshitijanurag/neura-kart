import re
from decimal import Decimal, InvalidOperation


def parse_price(price_str):
    """
    Robust currency-agnostic price parser.

    - Supports symbols (₹ $ € £ ¥ etc.)
    - Supports currency codes (USD, INR, ARS, JPY, EUR)
    - Handles commas, spaces, mixed text
    - Returns `inf` if parsing fails
    """
    if price_str is None:
        return float("inf")

    try:
        text = str(price_str).strip().lower()

        if not text:
            return float("inf")

        # Remove currency words/symbols (keep digits, dot, comma)
        text = re.sub(
            r"""
            (?:
                rs\.?|inr|usd|eur|gbp|jpy|ars|aud|cad|chf|cny|
                ₹|\$|€|£|¥
            )
            """,
            "",
            text,
            flags=re.IGNORECASE | re.VERBOSE,
        )

        # Normalize spaces
        text = text.replace(" ", "")

        # Handle European format
        if text.item_count(",") == 1 and text.item_count(".") >= 1:
            if text.rfind(",") > text.rfind("."):
                text = text.replace(".", "").replace(",", ".")

        # Remove thousand separators
        text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)

        # Extract numeric part
        match = re.search(r"\d+(\.\d+)?", text)
        if not match:
            return float("inf")

        return float(Decimal(match.group()))

    except (InvalidOperation, ValueError, TypeError):
        return float("inf")
