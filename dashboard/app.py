"""Egypt crime analytics — dark, insight-driven dashboard (Gold star schema)."""

from __future__ import annotations

import html
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from dashboard import charts as C  # noqa: E402
from dashboard.db import load_incidents, load_items, load_quality_audit  # noqa: E402
from dashboard.icons import CRIME_ICON, HERO, ITEM_ICON, svg, tint, visual  # noqa: E402
from dashboard.labels import (  # noqa: E402
    CRIME_LABELS_AR, CRIME_LABELS_BI, EVENT_LABELS_AR, EVENT_LABELS_BI, GOVERNORATE_COORDS, PALETTE,
    REGION_LABELS_AR, REGION_LABELS_BI, fmt_egp, fmt_kg,
)

st.set_page_config(page_title="تحليلات الجرائم في مصر · Egypt Crime Analytics", page_icon="🛡️",
                   layout="wide", initial_sidebar_state="expanded")


@st.cache_data(ttl=600, show_spinner=False)
def _data():
    return load_incidents(), load_items(), load_quality_audit()


def _css(is_ar: bool) -> None:
    d = "rtl" if is_ar else "ltr"
    a = "right" if is_ar else "left"
    st.markdown(f"""
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=JetBrains+Mono:wght@500&display=swap" rel="stylesheet">
<style>
html, body, [class*="css"] {{ font-family:'IBM Plex Sans Arabic',sans-serif; }}
[data-testid="stAppViewContainer"] {{ background: radial-gradient(1200px 500px at 85% -10%, #12304a55, transparent), #0B1320; direction:{d}; text-align:{a}; }}
[data-testid="stSidebar"] {{ background:#0F1A2B; border-inline-end:1px solid #25344F; direction:{d}; text-align:{a}; }}
[data-testid="stHeader"] {{ background:transparent; }}
[data-testid="stSlider"] {{ direction:ltr; }}
.js-plotly-plot, .plot-container {{ direction:ltr !important; }}
.block-container {{ max-width:1400px; padding-top:2.6rem; }}
h2,h3 {{ color:#E6EDF7; letter-spacing:.2px; }}
.hero {{ position:relative; border-radius:18px; overflow:hidden; border:1px solid #25344F; margin-bottom:1rem; }}
.hero-svg {{ width:100%; height:190px; display:block; }}
.hero-txt {{ position:absolute; inset:0; padding:1.4rem 1.8rem; display:flex; flex-direction:column; justify-content:center; }}
.hero-k {{ color:#5EEAD4; font-size:.78rem; font-weight:600; letter-spacing:.08em; }}
.hero-t {{ font-size:1.9rem; font-weight:700; color:#fff; margin:.2rem 0; max-width:70%; line-height:1.3; }}
.hero-s {{ color:#9FB1CC; font-size:.92rem; max-width:65%; }}
.kgrid {{ display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:.8rem; margin:.4rem 0 1rem; }}
@media(max-width:1100px){{ .kgrid{{grid-template-columns:repeat(2,1fr);}} .hero-t,.hero-s{{max-width:100%}} }}
.kpi {{ background:linear-gradient(160deg,#16253F,#111C30); border:1px solid #25344F; border-radius:14px; padding:.9rem 1rem; position:relative; overflow:hidden; }}
.kpi::after {{ content:""; position:absolute; inset-inline-end:-18px; top:-18px; width:70px; height:70px; border-radius:50%; background:var(--c); opacity:.14; }}
.kpi-i {{ color:var(--c); margin-bottom:.35rem; }}
.kpi-l {{ color:#93A4BD; font-size:.76rem; font-weight:600; }}
.kpi-v {{ font-size:1.55rem; font-weight:700; color:#fff; font-variant-numeric:tabular-nums; white-space:nowrap; }}
.kpi-s {{ color:#7F90AB; font-size:.74rem; margin-top:.2rem; }}
.kpi-b {{ display:inline-block; background:#1B3A4B; color:#5EEAD4; border-radius:6px; font-size:.7rem; padding:.05rem .45rem; margin-top:.25rem; }}
.slice {{ background:#13203A; border:1px solid #25344F; border-inline-start:3px solid #5EEAD4; border-radius:8px; padding:.5rem .9rem; font-size:.85rem; margin-bottom:.8rem; }}
.ins-grid {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:.8rem; margin:.4rem 0 1.1rem; }}
@media(max-width:1100px){{ .ins-grid{{grid-template-columns:1fr;}} }}
.ins {{ background:linear-gradient(160deg,#16253F,#111C30); box-shadow:0 0 0 1px #25344F, 0 10px 30px -18px var(--c); border:1px solid #25344F; border-radius:14px; padding:.9rem 1rem; display:flex; gap:.8rem; align-items:flex-start; }}
.ins-ic {{ flex:0 0 auto; width:42px; height:42px; border-radius:11px; display:flex; align-items:center; justify-content:center; background:color-mix(in srgb,var(--c) 18%,transparent); color:var(--c); }}
.ins-l {{ flex:0 0 auto; }}
.ins-big {{ font-size:1.5rem; font-weight:700; color:var(--c); line-height:1.25; font-variant-numeric:tabular-nums; }}
.ins-t {{ display:flex; gap:.35rem; align-items:center; font-weight:700; font-size:.9rem; color:#E6EDF7; margin-bottom:.15rem; }}
.ins-x {{ font-size:.83rem; color:#A9B8CF; line-height:1.55; }}
.cgrid {{ display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:.8rem; margin:.5rem 0 1rem; }}
@media(max-width:1100px){{ .cgrid{{grid-template-columns:repeat(2,1fr);}} }}
.cat {{ background:#13203A; border:1px solid #25344F; border-radius:14px; overflow:hidden; transition:transform .15s,border-color .15s; }}
.cat:hover {{ transform:translateY(-3px); border-color:var(--c); }}
.cat-art {{ display:flex; align-items:center; justify-content:center; }}
.cat-b {{ padding:.7rem .85rem .85rem; }}
.cat-n {{ font-weight:700; font-size:.95rem; color:#fff; }}
.cat-m {{ display:flex; justify-content:space-between; gap:.4rem; margin-top:.45rem; font-size:.74rem; color:#93A4BD; }}
.cat-m b {{ display:block; color:var(--c); font-size:1.05rem; font-variant-numeric:tabular-nums; }}
.cat-bar {{ height:4px; background:#1E2C45; border-radius:3px; margin-top:.55rem; }}
.cat-bar i {{ display:block; height:100%; background:var(--c); border-radius:3px; }}
.dossier {{ background:#13203A; border:1px solid #25344F; border-top:3px solid #5EEAD4; border-radius:12px; padding:1rem 1.2rem; margin-top:.6rem; }}
.pill {{ display:inline-block; background:#1B2A45; border:1px solid #2B3D5E; border-radius:6px; padding:.12rem .55rem; font-size:.76rem; margin-inline-end:.4rem; margin-bottom:.3rem; }}
.audit {{ display:flex; justify-content:space-between; align-items:center; background:#13203A; border:1px solid #25344F; border-radius:8px; padding:.55rem .9rem; margin-bottom:.4rem; font-size:.87rem; }}
.ok {{ background:#123524; color:#86EFAC; font-family:'JetBrains Mono'; font-size:.72rem; padding:.12rem .5rem; border-radius:5px; }}
.bad {{ background:#3B1618; color:#FCA5A5; font-family:'JetBrains Mono'; font-size:.72rem; padding:.12rem .5rem; border-radius:5px; }}
.num {{ direction:ltr; display:inline-block; unicode-bidi:isolate; }}
</style>""", unsafe_allow_html=True)


def _h(raw: str) -> str:
    return "\n".join(l.strip() for l in raw.splitlines() if l.strip())


def _kpi(icon, label, value, sub, color, badge=None):
    b = f'<div class="kpi-b">{html.escape(badge)}</div>' if badge else ""
    return (f'<div class="kpi" style="--c:{color}"><div class="kpi-i">{svg(icon, 26, color)}</div>'
            f'<div class="kpi-l">{html.escape(label)}</div><div class="kpi-v">{html.escape(value)}</div>{b}'
            f'<div class="kpi-s">{html.escape(sub)}</div></div>')


def _ring(pct: float, color: str, size: int = 64) -> str:
    """Circular gauge (SVG donut) with the percentage in the centre."""
    pct = max(0.0, min(100.0, float(pct)))
    r, c = 26, 2 * 3.14159 * 26
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 64 64"><circle cx="32" cy="32" r="{r}" fill="none" stroke="#1E2C45" stroke-width="7"/>'
            f'<circle cx="32" cy="32" r="{r}" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round" '
            f'stroke-dasharray="{c * pct / 100:.1f} {c:.1f}" transform="rotate(-90 32 32)"/>'
            f'<text x="32" y="37" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">{pct:.0f}%</text></svg>')


def _insight(icon, color, title, text, big=None, pct=None):
    left = _ring(pct, color) if pct is not None else f'<div class="ins-ic">{svg(icon, 24, color)}</div>'
    b = f'<div class="ins-big">{html.escape(str(big))}</div>' if big else ""
    return (f'<div class="ins" style="--c:{color}"><div class="ins-l">{left}</div>'
            f'<div><div class="ins-t">{svg(icon, 15, color)} {html.escape(title)}</div>{b}<div class="ins-x">{html.escape(text)}</div></div></div>')


def _fmt_gov(g: str, ar: bool) -> str:
    c = GOVERNORATE_COORDS.get(g)
    return g if ar or not c else f"{g} · {c[2]}"


# ------------------------------------------------------------------ auto insights
def build_insights(df: pd.DataFrame, items: pd.DataFrame, ar: bool, crime_col: str, gov_fmt) -> list[tuple]:
    """Returns (icon, color, title, text) tuples. Every statement is computed from the filtered slice."""
    t = lambda a, e: a if ar else e  # noqa: E731
    out: list[tuple] = []
    n = len(df)
    if n == 0:
        return out
    days = C.WEEKDAYS_AR if ar else C.WEEKDAYS_EN

    m = df.groupby("year_month").size()
    if len(m) >= 3:
        pk = m.idxmax()
        out.append(("calendar", PALETTE["ochre"], t("ذروة النشر الشهرية", "Peak month"),
                    t(f"أعلى شهر هو {pk} بعدد {m.max():,} بيانًا — ({m.max() / m.mean():.1f}× المتوسط الشهري {m.mean():.0f}).",
                      f"{pk} is the busiest month with {m.max():,} releases ({m.max() / m.mean():.1f}x the monthly mean)."), f"{m.max():,}", min(m.max() / m.mean() * 50 / 2, 100)))
        if len(m) >= 6:
            last, prev = m.iloc[-3:].mean(), m.iloc[-6:-3].mean()
            if prev > 0:
                ch = (last / prev - 1) * 100
                out.append(("trend", PALETTE["teal"] if ch <= 0 else PALETTE["crimson"], t("اتجاه آخر 3 أشهر", "Last-3-month trend"),
                            t(f"متوسط آخر 3 أشهر {last:.0f} مقابل {prev:.0f} في الـ3 أشهر السابقة ({ch:+.0f}%).",
                              f"Last 3 months average {last:.0f} vs {prev:.0f} before ({ch:+.0f}%)."), f"{ch:+.0f}%"))
        z = (m - m.mean()) / m.std() if m.std() else m * 0
        an = z[z > 2]
        if len(an):
            out.append(("alert", PALETTE["crimson"], t("أشهر شاذة إحصائيًا", "Statistical outliers"),
                        t(f"{len(an)} شهر/أشهر فوق انحرافين معياريين: " + "، ".join(an.index[:3]) + ".",
                          f"{len(an)} month(s) above 2σ: " + ", ".join(an.index[:3]) + "."), f"{len(an)}"))

    wd = df["full_date"].dt.dayofweek.value_counts()
    if len(wd):
        out.append(("bolt", PALETTE["navy"], t("أكثر الأيام نشاطًا", "Busiest weekday"),
                    t(f"يوم {days[wd.idxmax()]} الأعلى ({wd.max() / n * 100:.0f}% من البيانات) وأقلها {days[wd.idxmin()]}.",
                      f"{days[wd.idxmax()]} leads with {wd.max() / n * 100:.0f}% of releases; {days[wd.idxmin()]} is lowest."), days[wd.idxmax()], wd.max() / n * 100))

    g = df[df["governorate"] != "unknown"]["governorate"].value_counts()
    if len(g):
        cum = g.cumsum() / g.sum()
        k50 = int((cum < 0.5).sum()) + 1
        out.append(("pin", PALETTE["ochre"], t("تركّز جغرافي", "Geographic concentration"),
                    t(f"{gov_fmt(g.index[0])} الأولى بـ{g.iloc[0] / g.sum() * 100:.0f}% من البيانات المحددة؛ و{k50} محافظة/محافظات فقط تغطي 50%.",
                      f"{gov_fmt(g.index[0])} leads with {g.iloc[0] / g.sum() * 100:.0f}%; just {k50} governorate(s) cover 50%."), gov_fmt(g.index[0]), g.iloc[0] / g.sum() * 100))

    cg = df.groupby(crime_col).agg(n=("incident_key", "count"), d=("death_count", "sum"), a=("arrested_count", "sum"))
    big = cg[cg["n"] >= 15]
    if len(big):
        top = cg["n"].idxmax()
        out.append(("shield", PALETTE["navy"], t("أكثر الجرائم تكرارًا", "Most frequent crime"),
                    t(f"«{top}» تمثل {cg.loc[top, 'n'] / n * 100:.0f}% من البيانات.", f"“{top}” is {cg.loc[top, 'n'] / n * 100:.0f}% of releases."), top, cg.loc[top, 'n'] / n * 100))
        lr = (big["d"] / big["n"] * 100).sort_values(ascending=False)
        if lr.iloc[0] > 0:
            out.append(("cross", PALETTE["crimson"], t("الأعلى فتكًا", "Deadliest category"),
                        t(f"«{lr.index[0]}»: {lr.iloc[0]:.1f} وفاة لكل 100 بيان ({int(big.loc[lr.index[0], 'd'])} وفاة).",
                          f"“{lr.index[0]}”: {lr.iloc[0]:.1f} deaths per 100 releases."), f"{lr.iloc[0]:.1f} / 100"))
        ar_ = (big["a"] / big["n"]).sort_values(ascending=False)
        out.append(("users", PALETTE["teal"], t("الأكثر ضبطًا للأفراد", "Most arrests per release"),
                    t(f"«{ar_.index[0]}» بمتوسط {ar_.iloc[0]:.1f} موقوف لكل بيان.", f"“{ar_.index[0]}” averages {ar_.iloc[0]:.1f} arrests per release."), f"{ar_.iloc[0]:.1f} / {t('بيان','release')}"))

    camp = df["is_campaign"].mean() * 100
    out.append(("scale", PALETTE["violet"], t("وقائع منفردة أم حملات؟", "Single vs campaigns"),
                t(f"الحملات المجمعة {camp:.0f}% من البيانات وتحمل {df.loc[df['is_campaign'], 'arrested_count'].sum() / max(df['arrested_count'].sum(), 1) * 100:.0f}% من الموقوفين.",
                  f"Campaigns are {camp:.0f}% of releases carrying {df.loc[df['is_campaign'], 'arrested_count'].sum() / max(df['arrested_count'].sum(), 1) * 100:.0f}% of arrests."), None, camp))

    yrs = sorted(df["year"].unique())
    if len(yrs) >= 2:
        a, b = yrs[-2], yrs[-1]
        ca = df[df["year"] == a][crime_col].value_counts()
        cb = df[df["year"] == b][crime_col].value_counts()
        j = pd.concat([ca, cb], axis=1, keys=["a", "b"]).fillna(0)
        j = j[j["a"] >= 10]
        if len(j):
            gr = ((j["b"] / j["a"] - 1) * 100).sort_values(ascending=False)
            out.append(("trend", PALETTE["green"], t(f"الأسرع نموًا {a}→{b}", f"Fastest growing {a}→{b}"),
                        t(f"«{gr.index[0]}» ({gr.iloc[0]:+.0f}%) بينما «{gr.index[-1]}» ({gr.iloc[-1]:+.0f}%).",
                          f"“{gr.index[0]}” ({gr.iloc[0]:+.0f}%) while “{gr.index[-1]}” ({gr.iloc[-1]:+.0f}%)."), f"{gr.iloc[0]:+.0f}%"))

    dr = items[items["item_category"] == "drugs"].dropna(subset=["quantity_kg"])
    if len(dr):
        r = dr.sort_values("quantity_kg", ascending=False).iloc[0]
        tt = df[df["incident_key"] == r["incident_key"]]["title"]
        out.append(("pill", PALETTE["ochre"], t("أكبر ضبطية مخدرات", "Largest drug seizure"),
                    t(f"{fmt_kg(r['quantity_kg'])} — {str(tt.iloc[0])[:70] if len(tt) else ''}", f"{fmt_kg(r['quantity_kg'], 'en')} — {str(tt.iloc[0])[:70] if len(tt) else ''}"), fmt_kg(r['quantity_kg'], 'ar' if ar else 'en')))
    fv = df.dropna(subset=["financial_value"])
    if len(fv):
        r = fv.sort_values("financial_value", ascending=False).iloc[0]
        out.append(("cash", PALETTE["green"], t("أكبر قضية مالية", "Largest financial case"),
                    str(r['title'])[:80], fmt_egp(r['financial_value'], 'ar' if ar else 'en')))

    unk = (df["governorate"] == "unknown").mean() * 100
    out.append(("search", PALETTE["stone"], t("فجوة بيانات", "Data gap"),
                t(f"{unk:.0f}% من البيانات بلا محافظة محددة (حملات عامة) فلا تظهر على الخريطة.",
                  f"{unk:.0f}% of releases have no governorate (national campaigns) and are not mapped."), None, unk))
    return out


# ------------------------------------------------------------------ main
def main() -> None:
    inc, items, audit = _data()

    st.session_state.setdefault("ui_lang", "العربية")
    lang_sel = st.sidebar.radio("اللغة · Language", ["العربية", "English"], key="ui_lang", horizontal=True)
    ar = lang_sel == "العربية"
    lc = "ar" if ar else "bi"
    t = lambda a, e: a if ar else e  # noqa: E731
    _css(ar)

    region_map = REGION_LABELS_AR if ar else REGION_LABELS_BI
    crime_map = CRIME_LABELS_AR if ar else CRIME_LABELS_BI
    event_map = EVENT_LABELS_AR if ar else EVENT_LABELS_BI
    crime_col, event_col, region_col = f"crime_label_{lc}", f"event_label_{lc}", f"region_label_{'ar' if ar else 'bi'}"
    item_col = f"item_category_{lc}"
    gov_fmt = lambda g: _fmt_gov(g, ar)  # noqa: E731

    # ---- filters
    y0, y1 = int(inc["year"].min()), int(inc["year"].max())
    defaults = {"f_scope": "all", "f_years": (y0, y1), "f_regions": [], "f_govs": [], "f_crimes": [], "f_events": [], "f_search": ""}
    for k, v in defaults.items():
        st.session_state.setdefault(k, list(v) if isinstance(v, list) else v)
    sb = st.sidebar
    sb.markdown(f"### {t('التصفية', 'Filters')}")
    scope = sb.radio(t("النطاق", "Scope"), ["all", "single"], key="f_scope",
                     format_func=lambda c: t("كل البيانات", "All releases") if c == "all" else t("وقائع منفردة فقط", "Single incidents only"))
    yrs = sb.slider(t("السنة", "Year"), y0, y1, key="f_years") if y0 < y1 else (y0, y1)
    regs = sb.multiselect(t("الإقليم", "Region"), inc["region"].value_counts().index.tolist(), key="f_regions",
                          format_func=lambda c: region_map.get(c, c))
    pool = inc[inc["governorate"] != "unknown"]
    if regs:
        pool = pool[pool["region"].isin(regs)]
    gopts = pool["governorate"].value_counts().index.tolist()
    st.session_state["f_govs"] = [g for g in st.session_state["f_govs"] if g in gopts]
    govs = sb.multiselect(t("المحافظة", "Governorate"), gopts, key="f_govs", format_func=gov_fmt)
    crimes = sb.multiselect(t("نوع الجريمة", "Crime type"), inc["crime_category"].value_counts().index.tolist(), key="f_crimes",
                            format_func=lambda c: crime_map.get(c, c))
    events = sb.multiselect(t("نوع العملية", "Operation"), inc["event_type"].value_counts().index.tolist(), key="f_events",
                            format_func=lambda c: event_map.get(c, c))
    q = sb.text_input(t("بحث في العناوين", "Search headlines"), key="f_search")

    def _reset():
        for k, v in defaults.items():
            st.session_state[k] = list(v) if isinstance(v, list) else v
    sb.button(t("إعادة ضبط", "Reset"), on_click=_reset, width="stretch")

    mask = pd.Series(True, index=inc.index)
    if scope == "single":
        mask &= ~inc["is_campaign"]
    mask &= inc["year"].between(*yrs)
    if regs:
        mask &= inc["region"].isin(regs)
    if govs:
        mask &= inc["governorate"].isin(govs)
    if crimes:
        mask &= inc["crime_category"].isin(crimes)
    if events:
        mask &= inc["event_type"].isin(events)
    if q.strip():
        mask &= inc["title"].fillna("").str.lower().str.contains(q.strip().lower(), regex=False)
    df = inc[mask].copy()
    it = items[items["incident_key"].isin(df["incident_key"])].copy()
    it_dt = it.merge(df[["incident_key", "full_date"]], on="incident_key", how="left")

    # ---- hero
    d0, d1 = inc["full_date"].min().strftime("%Y-%m-%d"), inc["full_date"].max().strftime("%Y-%m-%d")
    st.markdown(_h(f"""<div class="hero">{HERO}<div class="hero-txt">
        <div class="hero-k">{t('تحليلات الجرائم · الطبقة الذهبية', 'CRIME ANALYTICS · GOLD LAYER')} · <span class="num">{d0} → {d1}</span></div>
        <div class="hero-t">{t('تحليل الجرائم في مصر', 'Crime Analytics — Egypt')}</div>
        <div class="hero-s">{t('من نصوص الأخبار إلى رؤى: أنماط زمنية، جغرافيا، أنواع الجرائم، المضبوطات، وجودة البيانات.', 'From raw news text to insight: time patterns, geography, crime mix, seizures and data quality.')}</div>
        </div></div>"""), unsafe_allow_html=True)

    if len(df) < len(inc):
        st.markdown(f'<div class="slice"><b>{t("النطاق النشط", "Active slice")}:</b> {len(df):,} / {len(inc):,}</div>', unsafe_allow_html=True)
    if df.empty:
        st.info(t("لا توجد بيانات تطابق الفلاتر. جرّب إعادة الضبط.", "No records match the filters. Try Reset."))
        return

    # ---- KPIs
    n = len(df)
    arr, dea = int(df["arrested_count"].sum()), int(df["death_count"].sum())
    drug_rows = it[it["item_category"] == "drugs"]
    kg = float(drug_rows["quantity_kg"].fillna(0).sum())
    fv = df["financial_value"].dropna()
    sing, camp = int((~df["is_campaign"]).sum()), int(df["is_campaign"].sum())
    clash = int(df.loc[df["event_type"] == "armed_clash", "death_count"].sum())
    kp = [
        _kpi("doc", t("الوقائع المرصودة", "Incidents"), f"{n:,}", t(f"{sing:,} منفردة · {camp:,} حملة", f"{sing:,} single · {camp:,} campaigns"), PALETTE["navy"]),
        _kpi("users", t("الموقوفون", "Arrests"), f"{arr:,}", t(f"متوسط {arr / n:.1f} لكل بيان", f"avg {arr / n:.1f} / release"), PALETTE["teal"]),
        _kpi("cross", t("الوفيات", "Fatalities"), f"{dea:,}", t(f"{clash:,} في تبادل إطلاق نار", f"{clash:,} in armed clashes"), PALETTE["crimson"]),
        _kpi("pill", t("مضبوطات المخدرات", "Narcotics"), fmt_kg(kg, "ar" if ar else "en"), t(f"{len(drug_rows):,} سجل حرز", f"{len(drug_rows):,} records"), PALETTE["ochre"]),
        _kpi("cash", t("القيمة المالية", "Stated value"), fmt_egp(fv.sum(), "ar" if ar else "en") if len(fv) else "—",
             t(f"{len(fv):,} بيان · وسيط {fmt_egp(fv.median(), 'ar') if len(fv) else '—'}", f"{len(fv):,} cases"), PALETTE["green"]),
    ]
    st.markdown(f'<div class="kgrid">{"".join(kp)}</div>', unsafe_allow_html=True)

    tabs = st.tabs([t("نظرة عامة", "Overview"), t("رؤى وتحليلات", "Insights"), t("الجغرافيا", "Geography"),
                    t("الجرائم", "Crimes"), t("المضبوطات", "Seizures"), t("جودة البيانات", "Data quality"), t("السجل", "Ledger")])
    pl = lambda f: st.plotly_chart(f, width="stretch", theme=None)  # noqa: E731

    # ===== Overview
    with tabs[0]:
        st.subheader(t("المسار الشهري", "Monthly trajectory"))
        st.caption(t("الأعمدة = عدد البيانات، الخط الذهبي = متوسط 3 أشهر، الماسة الحمراء = شهر شاذ إحصائيًا.", "Bars = releases, gold = 3M average, red diamond = statistical outlier."))
        pl(C.chart_monthly_trajectory(df, lc))
        a, b = st.columns([1.15, 1])
        with a:
            st.subheader(t("أعلى 10 جرائم", "Top 10 crimes"))
            tc = df.groupby(crime_col).size().rename("n").reset_index().nlargest(10, "n")
            pl(C.chart_ranked_barh(tc, crime_col, "n", PALETTE["navy"], height=360))
        with b:
            st.subheader(t("منفردة مقابل حملات", "Single vs campaigns"))
            pl(C.chart_operation_divergence(df, lc))
        st.subheader(t("تطور أنواع الجرائم ربع سنويًا", "Crime mix over time (quarterly)"))
        pl(C.chart_crime_trend(df, lc))

    # ===== Insights
    with tabs[1]:
        st.subheader(t("أهم ما يخبرنا به المحلل الآلي", "Key findings (auto-computed from the current filters)"))
        ins = build_insights(df, it, ar, crime_col, gov_fmt)
        st.markdown(f'<div class="ins-grid">{"".join(_insight(*i) for i in ins)}</div>', unsafe_allow_html=True)
        d1_, d2_, d3_ = st.columns(3)
        with d1_:
            st.subheader(t("حصة كل جريمة", "Crime share"))
            pl(C.chart_donut(df, crime_col, t("جريمة", "crimes"), 7))
        with d2_:
            st.subheader(t("حصة الأقاليم", "Region share"))
            pl(C.chart_donut(df, region_col, t("إقليم", "regions"), 7))
        with d3_:
            st.subheader(t("أنواع العمليات", "Operation types"))
            pl(C.chart_donut(df, event_col, t("عملية", "ops"), 6))
        a, b = st.columns(2)
        with a:
            st.subheader(t("أيام الأسبوع", "Weekday pattern"))
            pl(C.chart_weekday(df, lc))
        with b:
            st.subheader(t("الموسمية: اليوم × الشهر", "Seasonality: weekday × month"))
            pl(C.chart_season_heatmap(df, lc))
        st.subheader(t("بصمة كل جريمة: الحجم × شدة الضبط × الوفيات", "Crime fingerprint: volume × arrests × fatalities"))
        st.caption(t("حجم الفقاعة ولونها = الوفيات (الأحمر أعلى). المحور الأفقي لوغاريتمي.", "Bubble size/colour = fatalities (red = higher). Log x-axis."))
        pl(C.chart_crime_bubble(df, lc))
        a, b = st.columns([1.1, 1])
        with a:
            st.subheader(t("خريطة حرارة: محافظة × جريمة", "Heatmap: governorate × crime"))
            pl(C.chart_gov_crime_heatmap(df, lc, gov_fmt))
        with b:
            st.subheader(t("الجرائم وتصنيفاتها الفرعية", "Crimes → subcategories"))
            pl(C.chart_sunburst(df, lc))

    # ===== Geography
    with tabs[2]:
        mk = st.radio(t("المؤشر", "Metric"), ["releases", "arrests", "deaths", "financial"], horizontal=True, key="metric_select",
                      format_func=lambda m: {"releases": t("البيانات", "Releases"), "arrests": t("الموقوفون", "Arrests"),
                                             "deaths": t("الوفيات", "Deaths"), "financial": t("القيمة (ج.م)", "Value (EGP)")}[m])
        color = {"releases": PALETTE["navy"], "arrests": PALETTE["teal"], "deaths": PALETTE["crimson"], "financial": PALETTE["ochre"]}[mk]
        known = df[df["governorate"] != "unknown"]
        unk = int((df["governorate"] == "unknown").sum())
        if known.empty:
            st.info(t("لا توجد بيانات بمحافظات محددة.", "No governorate-level data."))
        else:
            ga = known.groupby("governorate", as_index=False).agg(releases=("incident_key", "count"), arrests=("arrested_count", "sum"),
                                                                  deaths=("death_count", "sum"), financial=("financial_value", "sum"))
            ga["financial"] = ga["financial"].fillna(0)
            ga["lat"] = ga["governorate"].map(lambda g: GOVERNORATE_COORDS.get(g, (None, None, g))[0])
            ga["lon"] = ga["governorate"].map(lambda g: GOVERNORATE_COORDS.get(g, (None, None, g))[1])
            ga["gov_disp"] = ga["governorate"].map(gov_fmt)
            a, b = st.columns([1.25, 1])
            with a:
                st.subheader(t("الخريطة", "Map"))
                lbl = {"releases": t("البيانات", "Releases"), "arrests": t("الموقوفون", "Arrests"), "deaths": t("الوفيات", "Deaths"), "financial": t("القيمة", "Value")}[mk]
                pl(C.chart_egypt_map(ga.dropna(subset=["lat", "lon"]), mk, lbl, color, "{:,.0f}", 450, lc))
            with b:
                st.subheader(t("أعلى 12 محافظة", "Top 12 governorates"))
                pl(C.chart_ranked_barh(ga.nlargest(12, mk), "gov_disp", mk, color, height=450,
                                       formatter=(lambda v: fmt_egp(v, lc if lc == "ar" else "en")) if mk == "financial" else None))
            st.subheader(t("منحنى التركّز (باريتو)", "Concentration (Pareto)"))
            pl(C.chart_pareto(ga, lc))
            ga["apr"] = ga["arrests"] / ga["releases"]
            st.subheader(t("متوسط الموقوفين لكل بيان حسب المحافظة", "Avg arrests per release by governorate"))
            pl(C.chart_ranked_barh(ga[ga["releases"] >= 8].nlargest(12, "apr"), "gov_disp", "apr", PALETTE["teal"], "{:.1f}", 400))
        if unk:
            st.caption(t(f"{unk:,} بيان بلا محافظة محددة (حملات عامة) لا يظهر على الخريطة ويظهر في الأقاليم.", f"{unk:,} releases have no governorate and appear only in regions."))
        st.subheader(t("الأقاليم", "Regions"))
        rg = df.groupby(region_col).size().rename("n").reset_index()
        pl(C.chart_ranked_barh(rg, region_col, "n", PALETTE["teal"], height=280,
                               highlight_map={region_map.get("unknown", "unknown"): PALETTE["stone"]}))

    # ===== Crimes (gallery)
    with tabs[3]:
        st.subheader(t("معرض الجرائم", "Crime gallery"))
        st.caption(t("لوضع صور حقيقية: ضع ملفًا باسم نوع الجريمة (مثل drugs.jpg) في dashboard/assets/crimes — وإلا تظهر أيقونة.",
                     "To use real photos drop a file named after the crime (e.g. drugs.jpg) in dashboard/assets/crimes — otherwise an icon is shown."))
        cg = df.groupby("crime_category").agg(n=("incident_key", "count"), a=("arrested_count", "sum"), d=("death_count", "sum")).sort_values("n", ascending=False)
        mx = cg["n"].max()
        cards = []
        for cat, r in cg.head(12).iterrows():
            col = tint(cat)
            cards.append(_h(f"""<div class="cat" style="--c:{col}">{visual(cat, "crime")}<div class="cat-b">
                <div class="cat-n">{html.escape(crime_map.get(cat, cat))}</div>
                <div class="cat-m"><span><b>{int(r.n):,}</b>{t('بيان', 'releases')}</span><span><b>{int(r.a):,}</b>{t('موقوف', 'arrests')}</span><span><b>{int(r.d):,}</b>{t('وفاة', 'deaths')}</span></div>
                <div class="cat-bar"><i style="width:{r.n / mx * 100:.0f}%"></i></div></div></div>"""))
        st.markdown(f'<div class="cgrid">{"".join(cards)}</div>', unsafe_allow_html=True)
        a, b = st.columns([1.2, 1])
        with a:
            st.subheader(t("الجريمة × نوع العملية", "Crime × operation"))
            pl(C.chart_crime_event_heatmap(df, lc))
        with b:
            st.subheader(t("الوفيات لكل 100 بيان", "Deaths per 100 releases"))
            pl(C.chart_lethality_rate(df, lc))
            st.caption(t("اللون الأحمر لتبادل إطلاق النار.", "Red marks armed clashes."))

    # ===== Seizures
    with tabs[4]:
        cs = it.groupby("item_category").agg(n=("bridge_id", "count"), kg=("quantity_kg", "sum")).sort_values("n", ascending=False)
        if cs.empty:
            st.info(t("لا مضبوطات في النطاق.", "No seizures in slice."))
        else:
            mx = cs["n"].max()
            cards = []
            for cat, r in cs.head(8).iterrows():
                col = tint(cat)
                cards.append(_h(f"""<div class="cat" style="--c:{col}">{visual(cat, "item", 80)}<div class="cat-b">
                    <div class="cat-n">{html.escape(str(it.loc[it['item_category'] == cat, item_col].iloc[0]))}</div>
                    <div class="cat-m"><span><b>{int(r.n):,}</b>{t('سجل', 'records')}</span></div>
                    <div class="cat-bar"><i style="width:{r.n / mx * 100:.0f}%"></i></div></div></div>"""))
            st.markdown(f'<div class="cgrid">{"".join(cards)}</div>', unsafe_allow_html=True)
        a, b = st.columns(2)
        with a:
            st.subheader(t("المضبوطات عبر الزمن", "Seizures over time"))
            pl(C.chart_items_trend(it_dt, lc))
        with b:
            st.subheader(t("أبرز المخدرات بالوزن", "Top narcotics by mass"))
            dd = drug_rows.dropna(subset=["drug_canonical"]).groupby("drug_canonical", as_index=False)["quantity_kg"].sum().nlargest(12, "quantity_kg")
            pl(C.chart_ranked_barh(dd, "drug_canonical", "quantity_kg", PALETTE["ochre"], height=360, formatter=lambda v: fmt_kg(v, "ar" if ar else "en")))
        st.caption(t(f"حماية من التضخم: الأعداد من جدول الحقائق، والكميات من جدول الجسر ({audit['unit_corrected_rows']:,} سجل موحد الوحدة).",
                     f"Anti-fanout: counts from the fact table, quantities from the bridge ({audit['unit_corrected_rows']:,} unit-corrected rows)."))

    # ===== Data quality
    with tabs[5]:
        cards = [
            ("Silver → Gold", f"{audit['silver_incidents']:,} → {audit['gold_incidents']:,}", t("بيانات بعد الاستبعاد", "incidents kept")),
            ("Items", f"{audit['silver_items']:,} → {audit['gold_items']:,}", t("سجلات الجسر", "bridge rows")),
            (t("وحدات مصححة", "Unit fixes"), f"{audit['unit_corrected_rows']:,}", "g/kg/ton"),
            (t("فواصل عشرية", "Decimal fixes"), f"{audit['fin_corrected_rows']:,}", t("قيم مالية", "financial values")),
            (t("قيم مالية مصرحة", "Stated values"), f"{audit['fin_stated_rows']:,}", f"{audit['zero_financials']:,} {t('أصفار وهمية', 'fake zeros')}"),
        ]
        st.markdown('<div class="kgrid">' + "".join(_kpi("shield", l, v, s, PALETTE["teal"]) for l, v, s in cards) + "</div>", unsafe_allow_html=True)
        checks = [
            ("rumor_admin_leaks = 0", audit["rumor_admin_leaks"] == 0, audit["rumor_admin_leaks"]),
            ("duplicate_news = 0", audit["duplicate_news"] == 0, audit["duplicate_news"]),
            ("unnormalized_units = 0", audit["unnormalized_units"] == 0, audit["unnormalized_units"]),
            ("max_drug_kg ≤ 5,000", float(audit["max_drug_kg"] or 0) <= 5000, f"{float(audit['max_drug_kg'] or 0):,.1f}"),
            ("zero_financials = 0", audit["zero_financials"] == 0, audit["zero_financials"]),
            ("max_financial ≤ 2B EGP", float(audit["max_financial"] or 0) <= 2e9, f"{float(audit['max_financial'] or 0):,.0f}"),
        ]
        for lab, ok, val in checks:
            st.markdown(f'<div class="audit"><span>{lab}</span><span><span class="num" style="color:#93A4BD;margin-inline-end:.6rem">{val}</span>'
                        f'<span class="{"ok" if ok else "bad"}">{"PASS" if ok else "FAIL"}</span></span></div>', unsafe_allow_html=True)
        a, b = st.columns(2)
        with a:
            st.subheader(t("عينات توحيد الأوزان", "Unit normalisation samples"))
            st.dataframe(audit["unit_samples"], width="stretch", hide_index=True)
        with b:
            st.subheader(t("عينات إصلاح القيم المالية", "Financial repair samples"))
            st.dataframe(audit["fin_samples"], width="stretch", hide_index=True)

    # ===== Ledger
    with tabs[6]:
        sort = st.radio(t("الترتيب", "Sort"), ["date", "arr", "dea", "fin"], horizontal=True, key="sort_select",
                        format_func=lambda s: {"date": t("الأحدث", "Newest"), "arr": t("الموقوفون", "Arrests"), "dea": t("الوفيات", "Deaths"), "fin": t("القيمة", "Value")}[s])
        col = {"date": "full_date", "arr": "arrested_count", "dea": "death_count", "fin": "financial_value"}[sort]
        sd = df.sort_values(col, ascending=False, na_position="last").reset_index(drop=True)
        st.download_button(t("تنزيل CSV", "Download CSV"), sd.to_csv(index=False).encode("utf-8-sig"), "moi_slice.csv", "text/csv")
        v = sd.head(500)
        tbl = pd.DataFrame({
            t("التاريخ", "Date"): v["full_date"].dt.strftime("%Y-%m-%d"),
            t("المحافظة", "Gov"): v["governorate"].map(lambda g: t("غير محدد", "Unspecified") if g == "unknown" else gov_fmt(g)),
            t("الجريمة", "Crime"): v[crime_col], t("العملية", "Operation"): v[event_col],
            t("الموقوفون", "Arrests"): v["arrested_count"].astype(int), t("الوفيات", "Deaths"): v["death_count"].astype(int),
            t("القيمة", "Value"): v["financial_value"].apply(lambda x: fmt_egp(x, "ar" if ar else "en")),
            t("العنوان", "Title"): v["title"].fillna(""),
        })
        ev = st.dataframe(tbl, width="stretch", hide_index=True, on_select="rerun", selection_mode="single-row", height=340)
        rows = ev.selection.rows if ev and hasattr(ev, "selection") else []
        r = v.iloc[rows[0] if rows else 0]
        cat = r["crime_category"]
        src = str(r["source_url"] or "")
        link = f' · <a href="{html.escape(src)}" target="_blank">{t("البيان الأصلي", "Source")}</a>' if src.startswith("http") else ""
        st.markdown(_h(f"""<div class="dossier"><div style="display:flex;gap:1rem;align-items:flex-start">
            <div style="color:{tint(cat)}">{svg(CRIME_ICON.get(cat, "dots"), 54, tint(cat), 1.3)}</div><div>
            <div><span class="pill">{html.escape(str(r[crime_col]))}</span><span class="pill">{html.escape(str(r[event_col]))}</span>
            <span class="pill">{html.escape(gov_fmt(r['governorate']) if r['governorate'] != 'unknown' else t('عام', 'Nationwide'))}</span></div>
            <div style="font-weight:700;font-size:1.05rem;line-height:1.6;margin:.4rem 0">{html.escape(str(r['title'] or ''))}</div>
            <div style="color:#93A4BD;font-size:.85rem"><span class="num">{r['full_date']:%Y-%m-%d}</span> · {t('الموقوفون', 'Arrests')}: <b>{int(r['arrested_count'])}</b> ·
            {t('الوفيات', 'Deaths')}: <b>{int(r['death_count'])}</b> · {t('المصابون', 'Injuries')}: <b>{int(r['injury_count'])}</b>{link}</div></div></div></div>"""),
                    unsafe_allow_html=True)
        lk = items[items["incident_key"] == r["incident_key"]]
        st.markdown(f"**{t('المضبوطات', 'Seized items')} ({len(lk)})**")
        if len(lk):
            st.dataframe(pd.DataFrame({t("الفئة", "Category"): lk[item_col], t("الصنف", "Item"): lk["item_type_clean"].fillna(""),
                                       t("الكمية", "Qty"): lk["quantity"].apply(lambda x: f"{x:,.2f}" if pd.notna(x) else "-"),
                                       t("الوحدة", "Unit"): lk["unit_clean"].fillna("-"),
                                       "kg": lk["quantity_kg"].apply(lambda x: f"{x:,.2f}" if pd.notna(x) else "-")}),
                         width="stretch", hide_index=True)


if __name__ == "__main__":
    main()
