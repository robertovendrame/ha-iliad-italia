"""Regression tests for Home Assistant entity metadata."""

from pathlib import Path
import re


INTEGRATION_DIR = Path(__file__).parents[1] / "custom_components" / "iliad_ita"


def _translated_descriptions(source: str) -> list[tuple[str, str | None]]:
    """Return translation keys and nearby fallback names."""
    pattern = re.compile(
        r'translation_key="(?P<key>[^"]+)",'
        r'(?P<body>(?:\n\s+[^\n]+){0,3})'
    )
    descriptions: list[tuple[str, str | None]] = []
    for match in pattern.finditer(source):
        name_match = re.search(r'name="([^"]+)"', match.group("body"))
        descriptions.append(
            (match.group("key"), name_match.group(1) if name_match else None)
        )
    return descriptions


def test_all_translated_entities_have_fallback_names() -> None:
    """Every translated entity must also have a usable fallback name."""
    files = ("sensor.py", "binary_sensor.py", "button.py")
    descriptions: list[tuple[str, str | None]] = []

    for filename in files:
        source = (INTEGRATION_DIR / filename).read_text(encoding="utf-8")
        descriptions.extend(_translated_descriptions(source))

    assert descriptions
    missing = [key for key, name in descriptions if not name or not name.strip()]
    assert not missing, f"Missing fallback entity names for: {missing}"
