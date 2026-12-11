"""Nhận diện địa điểm từ câu hỏi tiếng Việt (có hoặc không dấu)."""
import json
import unicodedata

from .config import LOCATIONS_FILE

LOCATIONS = json.loads(LOCATIONS_FILE.read_text(encoding="utf-8"))["locations"]
ALIASES = {
    "hcm": "TP.HCM", "tphcm": "TP.HCM", "ho chi minh": "TP.HCM", "sai gon": "TP.HCM", "saigon": "TP.HCM",
    "hn": "Hà Nội", "ha noi": "Hà Nội", "hanoi": "Hà Nội", "da nang": "Đà Nẵng", "can tho": "Cần Thơ",
}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower().strip()


def resolve(query: str) -> list[dict]:
    """Trả về danh sách vị trí khớp: ưu tiên quận/điểm đo, sau đó cả thành phố."""
    q = norm(query)
    exact = [l for l in LOCATIONS if norm(l["name"]) in q or norm(l["district"]) in q or l["location_id"] == q]
    if exact:
        return exact
    city = next((c for a, c in ALIASES.items() if a in q), None)
    return [l for l in LOCATIONS if (city and l["city"] == city) or norm(l["city"]) in q]


def known_places() -> str:
    return ", ".join(sorted({l["city"] for l in LOCATIONS}))
