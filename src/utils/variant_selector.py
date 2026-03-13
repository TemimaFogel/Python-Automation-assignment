"""Pick first or random value from variant options (size, color, etc.)."""

import random
import re
from typing import Dict, List

PLACEHOLDER_LABEL = re.compile(
    r"^\s*(please\s+select|select\s*(size|color|quantity|style)?|choose|-\s*)\s*$",
    re.I,
)
CUSTOM_OPTION_INVALID = re.compile(
    r"^\s*(select|choose|-\s*|out\s+of\s+stock|unavailable)\s*$",
    re.I,
)


class VariantSelector:
    def pick_first(self, values: List[str]) -> str:
        if not values:
            return ""
        valid = [v for v in values if v is not None and str(v).strip() != ""]
        return valid[0] if valid else ""

    def pick_random(self, values: List[str]) -> str:
        if not values:
            return ""
        valid = [v for v in values if v is not None and str(v).strip() != ""]
        if not valid:
            return ""
        return random.choice(valid)

    def get_random_selections(
        self, available_by_variant: Dict[str, List[str]]
    ) -> Dict[str, str]:
        result: Dict[str, str] = {}
        for key, vals in available_by_variant.items():
            chosen = self.pick_random(vals or [])
            if chosen != "":
                result[key] = chosen
        return result

    def is_placeholder_label(self, label: str) -> bool:
        if not label or not isinstance(label, str):
            return True
        t = label.strip()
        if t == "" or t == "-":
            return True
        return bool(PLACEHOLDER_LABEL.search(t))

    def is_custom_option_invalid(self, text: str) -> bool:
        if not text or not isinstance(text, str):
            return True
        t = text.strip()
        if t == "":
            return True
        if PLACEHOLDER_LABEL.search(t):
            return True
        return bool(CUSTOM_OPTION_INVALID.search(t))
