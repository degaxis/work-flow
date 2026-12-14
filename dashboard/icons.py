"""Original inline SVG icons + optional real photos (drop-in) for crime / item categories."""
from __future__ import annotations

import base64
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"

_P = {
    "pill": '<g transform="rotate(-45 12 12)"><rect x="2.5" y="8" width="19" height="8" rx="4"/><path d="M12 8v8"/></g>',
    "gun": '<path d="M3 7h13l3 2v3h-5.5l-1 5H9l1-5H3z"/><circle cx="8" cy="9.5" r=".6"/>',
    "impact": '<path d="M12 2l2.2 5.2L20 6l-2.6 5L22 14l-5.6.8L15 21l-3-4.4L9 21l-1.4-6.2L2 14l4.6-3L4 6l5.8 1.2z"/>',
    "card": '<rect x="2.5" y="5" width="19" height="14" rx="2"/><path d="M2.5 10h19M6 15h4"/>',
    "cart": '<circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M2 3h3l2.6 12.5h11L21 7H6"/>',
    "bag": '<path d="M5 8h14l-1 12H6z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
    "cash": '<rect x="2.5" y="6" width="19" height="12" rx="2"/><circle cx="12" cy="12" r="2.8"/><path d="M6 9v.01M18 15v.01"/>',
    "monitor": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4M9.5 10l2 2 3-4"/>',
    "car": '<path d="M4 16v-4l2-5h12l2 5v4zM4 16v2M20 16v2M4 12h16"/><circle cx="8" cy="14" r="1"/><circle cx="16" cy="14" r="1"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4.5"/><path d="M12 1v5M12 18v5M1 12h5M18 12h5"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "child": '<circle cx="12" cy="6" r="3"/><path d="M6 21v-5a6 6 0 0 1 12 0v5"/>',
    "pyramid": '<path d="M12 3L2.5 20h19z"/><path d="M12 3v17M7 12h10"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21M10.5 8v5M8 10.5h5"/>',
    "dots": '<circle cx="12" cy="12" r="9"/><path d="M8 12h.01M12 12h.01M16 12h.01"/>',
    "bullet": '<path d="M9 21V10a3 3 0 0 1 6 0v11zM9 14h6"/>',
    "phone": '<rect x="7" y="2.5" width="10" height="19" rx="2"/><path d="M11 18.5h2"/>',
    "tools": '<path d="M14.5 6.5a4 4 0 0 0 5 5L10 21l-4-4 9.5-9.5zM14.5 6.5l3-3"/>',
    "wallet": '<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18M16 14.5h2"/>',
    "paw": '<circle cx="7" cy="9" r="1.8"/><circle cx="17" cy="9" r="1.8"/><circle cx="10.5" cy="5.5" r="1.8"/><circle cx="13.5" cy="5.5" r="1.8"/><path d="M12 11c-3 0-5 3-5 5.5 0 2 2 2.5 5 2.5s5-.5 5-2.5C17 14 15 11 12 11z"/>',
    "box": '<path d="M3 7.5L12 3l9 4.5v9L12 21l-9-4.5zM3 7.5l9 4.5 9-4.5M12 12v9"/>',
    "shield": '<path d="M12 2.5l8 3v6c0 5-3.5 8.5-8 10-4.5-1.5-8-5-8-10v-6z"/><path d="M8.5 12l2.5 2.5L16 9.5"/>',
    "doc": '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h7"/>',
    "users": '<circle cx="9" cy="8" r="3"/><path d="M3 20v-2a5 5 0 0 1 10 0v2M16 5a3 3 0 0 1 0 6M18 20v-2a5 5 0 0 0-3-4.5"/>',
    "cross": '<path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z"/>',
    "pin": '<path d="M12 21s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="9" r="2.5"/>',
    "trend": '<path d="M3 17l6-6 4 4 8-9M15 6h6v6"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="16" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "alert": '<path d="M12 3L2 20h20z"/><path d="M12 10v5M12 17.5v.01"/>',
    "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    "scale": '<path d="M12 3v18M6 21h12M5 7h14M5 7l-3 7a3.5 3.5 0 0 0 6 0zM19 7l-3 7a3.5 3.5 0 0 0 6 0z"/>',
}

CRIME_ICON = {
    "drugs": "pill", "violence_assault": "impact", "fraud": "card", "commercial_fraud_supply": "cart",
    "other_crime": "dots", "theft_robbery": "bag", "financial_crimes": "cash", "false_news_cyber": "monitor",
    "weapons_firearms": "gun", "traffic_accident": "car", "homicide": "target", "kidnapping_extortion": "lock",
    "juvenile_exploitation": "child", "antiquities": "pyramid", "missing_person": "search",
}
ITEM_ICON = {
    "drugs": "pill", "weapon": "gun", "goods_commodities": "box", "phones_electronics": "phone",
    "vehicle": "car", "other": "dots", "ammunition": "bullet", "cash_valuables": "cash",
    "tools_equipment": "tools", "cards_wallets": "wallet", "animal": "paw",
}
_TINTS = ["#5EEAD4", "#F5B94A", "#7AA2F7", "#F28B82", "#C792EA", "#8BD17C", "#F78C6C", "#89DDFF"]


def tint(key: str) -> str:
    return _TINTS[sum(map(ord, str(key))) % len(_TINTS)]


def svg(name: str, size: int = 28, color: str = "currentColor", stroke: float = 1.7) -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round">{_P.get(name, _P["dots"])}</svg>')


def _photo(key: str) -> str | None:
    """Optional real photo: put dashboard/assets/crimes/<category>.jpg|png|webp (e.g. drugs.jpg)."""
    for ext, mime in (("jpg", "jpeg"), ("jpeg", "jpeg"), ("png", "png"), ("webp", "webp")):
        p = ASSETS / "crimes" / f"{key}.{ext}"
        if p.exists():
            return f"data:image/{mime};base64," + base64.b64encode(p.read_bytes()).decode()
    return None


def visual(key: str, kind: str = "crime", height: int = 96) -> str:
    """Header art for a category card: a photo if provided, otherwise a glowing icon panel."""
    icon = (CRIME_ICON if kind == "crime" else ITEM_ICON).get(key, "dots")
    col = tint(key)
    photo = _photo(key)
    if photo:
        return (f'<div class="cat-art" style="height:{height}px;background:linear-gradient(180deg,transparent 40%,#0B1320),'
                f'url({photo}) center/cover"></div>')
    return (f'<div class="cat-art" style="height:{height}px;color:{col};'
            f'background:radial-gradient(circle at 30% 20%,{col}33,transparent 60%),#0F1A2B">'
            f'{svg(icon, int(height*0.55), col, 1.4)}</div>')


HERO = """<svg viewBox="0 0 1200 200" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg" class="hero-svg">
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#0E2236"/><stop offset="1" stop-color="#0B1320"/></linearGradient>
<radialGradient id="r" cx=".85" cy=".3" r=".6"><stop offset="0" stop-color="#5EEAD4" stop-opacity=".28"/><stop offset="1" stop-color="#5EEAD4" stop-opacity="0"/></radialGradient></defs>
<rect width="1200" height="200" fill="url(#g)"/><rect width="1200" height="200" fill="url(#r)"/>
<g fill="#13294A" opacity=".9"><rect x="40" y="110" width="50" height="90"/><rect x="100" y="80" width="40" height="120"/><rect x="150" y="125" width="60" height="75"/><rect x="230" y="60" width="45" height="140"/><rect x="290" y="100" width="70" height="100"/><rect x="380" y="130" width="40" height="70"/><rect x="440" y="75" width="55" height="125"/><rect x="510" y="115" width="45" height="85"/><rect x="570" y="95" width="60" height="105"/><rect x="650" y="135" width="50" height="65"/><rect x="720" y="70" width="40" height="130"/><rect x="780" y="105" width="65" height="95"/></g>
<g fill="#F5B94A" opacity=".55"><rect x="110" y="95" width="5" height="5"/><rect x="240" y="80" width="5" height="5"/><rect x="455" y="95" width="5" height="5"/><rect x="585" y="115" width="5" height="5"/><rect x="730" y="90" width="5" height="5"/><rect x="305" y="120" width="5" height="5"/></g>
<g transform="translate(1010 30)" fill="none" stroke="#5EEAD4" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" opacity=".9"><path d="M60 0l60 22v45c0 38-26 66-60 78-34-12-60-40-60-78V22z"/><path d="M32 70l20 20 38-42"/></g>
<g stroke="#5EEAD4" opacity=".15"><path d="M0 40H1200M0 80H1200M0 120H1200M0 160H1200"/></g></svg>"""
