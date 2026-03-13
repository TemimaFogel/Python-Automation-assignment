"""Parse price strings from the UI into numbers."""

import re


class PriceParser:
    def parse(self, price_text: str) -> float | None:
        if not price_text or not isinstance(price_text, str):
            return None
        trimmed = price_text.strip()
        if not trimmed:
            return None

        normalized = re.sub(r",(\d)", r".\1", trimmed)

        range_match = re.search(
            r"(\d+\.?\d*|\.\d+)\s*(?:[-–—]\s*|\s+to\s+)\s*(\d+\.?\d*|\.\d+)",
            normalized,
            re.I,
        )
        if range_match:
            try:
                low = float(range_match.group(1))
                high = float(range_match.group(2))
                return min(low, high)
            except ValueError:
                pass

        first_price_match = re.search(
            r"(?:^|[\s$€£])(\d{1,6}(?:\.\d{1,2})?)(?:\s|$|[^\d.])",
            normalized,
        )
        if first_price_match:
            try:
                num = float(first_price_match.group(1))
                if 0 <= num < 1_000_000:
                    return num
            except ValueError:
                pass

        fallback_str = re.sub(r"[^\d.]", "", normalized)
        if fallback_str:
            try:
                fallback = float(fallback_str)
                if 0 <= fallback < 1_000_000:
                    return fallback
            except ValueError:
                pass
        return None
