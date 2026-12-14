"""Dark-theme Plotly chart builders for the crime analytics dashboard."""

from __future__ import annotations

import math
from typing import Callable

import pandas as pd
import plotly.graph_objects as go

from dashboard.labels import PALETTE, SERIES, fmt_egp

_FONT = "IBM Plex Sans Arabic, Plus Jakarta Sans, -apple-system, BlinkMacSystemFont, sans-serif"
WEEKDAYS_AR = ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
WEEKDAYS_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
_SCALE = [[0, "#0F1A2B"], [0.25, "#16406B"], [0.6, "#2FA3A0"], [1, "#F5B94A"]]


def _msg(ar: bool) -> str:
    return "لا توجد بيانات في النطاق المحدد" if ar else "No data in slice"


def _empty(message: str, height: int = 320) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=message, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False,
                       font=dict(family=_FONT, size=14, color=PALETTE["muted_ink"]))
    return style(fig, height)


def style(fig: go.Figure, height: int = 340, margin: dict | None = None) -> go.Figure:
    m = dict(l=18, r=24, t=30, b=36)
    if margin:
        m.update(margin)
    fig.update_layout(
        height=height, margin=m, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=_FONT, size=12, color=PALETTE["ink"]),
        hoverlabel=dict(bgcolor="#0B1320", bordercolor=PALETTE["teal"], font=dict(family=_FONT, size=12, color="#E6EDF7")),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=PALETTE["muted_ink"])),
    )
    fig.update_xaxes(showgrid=True, gridcolor=PALETTE["grid"], zeroline=False, linecolor=PALETTE["hairline"],
                     automargin=True, tickfont=dict(color=PALETTE["muted_ink"]))
    fig.update_yaxes(showgrid=False, zeroline=False, linecolor=PALETTE["hairline"], automargin=True,
                     tickfont=dict(color=PALETTE["muted_ink"]))
    return fig


apply_editorial_layout = style  # backwards-compatible name


def _col(lang: str, base: str) -> str:
    return f"{base}_ar" if lang == "ar" else f"{base}_bi"


# ----------------------------------------------------------------- time
def chart_monthly_trajectory(df: pd.DataFrame, lang: str = "ar") -> go.Figure:
    if df.empty:
        return _empty(_msg(lang == "ar"))
    ar = lang == "ar"
    m = df.groupby("year_month", as_index=False)["incident_key"].count().rename(columns={"incident_key": "n"}).sort_values("year_month")
    m["roll"] = m["n"].rolling(3, min_periods=1).mean()
    sd = m["n"].std()
    m["anom"] = (m["n"] - m["n"].mean()) / sd if sd and sd > 0 else 0
    fig = go.Figure()
    fig.add_bar(x=m["year_month"], y=m["n"], name="عدد البيانات" if ar else "Releases",
                marker_color=PALETTE["navy"], opacity=0.85,
                hovertemplate="<b>%{x}</b><br>%{y:,}<extra></extra>")
    fig.add_scatter(x=m["year_month"], y=m["roll"], mode="lines", name="متوسط 3 أشهر" if ar else "3M average",
                    line=dict(color=PALETTE["ochre"], width=3, shape="spline"))
    a = m[m["anom"] > 2]
    if not a.empty:
        fig.add_scatter(x=a["year_month"], y=a["n"], mode="markers", name="شذوذ إحصائي" if ar else "Anomaly",
                        marker=dict(size=13, color=PALETTE["crimson"], symbol="diamond", line=dict(color="#fff", width=1)))
    style(fig, 340, dict(t=46, b=48))
    fig.update_layout(legend=dict(orientation="h", y=1.1, x=0), xaxis=dict(type="category", tickangle=-30, nticks=14))
    return fig


def chart_crime_trend(df: pd.DataFrame, lang: str = "ar", top: int = 6) -> go.Figure:
    """Quarterly stacked area of the top crime categories."""
    if df.empty:
        return _empty(_msg(lang == "ar"))
    cc = _col(lang, "crime_label")
    w = df.copy()
    w["q"] = w["full_date"].dt.to_period("Q").astype(str)
    tops = w[cc].value_counts().head(top).index
    w[cc] = w[cc].where(w[cc].isin(tops), "أخرى" if lang == "ar" else "Other")
    p = w.groupby(["q", cc])["incident_key"].count().unstack(fill_value=0).sort_index()
    fig = go.Figure()
    for i, c in enumerate(p.columns):
        fig.add_scatter(x=p.index, y=p[c], name=c, mode="lines", stackgroup="one",
                        line=dict(width=0.8, color=SERIES[i % len(SERIES)]), fillcolor=SERIES[i % len(SERIES)] + "99")
    style(fig, 360, dict(t=20, b=40))
    fig.update_layout(legend=dict(orientation="h", y=-0.2))
    return fig


def chart_weekday(df: pd.DataFrame, lang: str = "ar") -> go.Figure:
    if df.empty:
        return _empty(_msg(lang == "ar"), 300)
    names = WEEKDAYS_AR if lang == "ar" else WEEKDAYS_EN
    c = df["full_date"].dt.dayofweek.value_counts().reindex(range(7), fill_value=0)
    colors = [PALETTE["ochre"] if v == c.max() else PALETTE["navy"] for v in c.values]
    fig = go.Figure(go.Bar(x=names, y=c.values, marker_color=colors, text=c.values, textposition="outside",
                           cliponaxis=False, textfont=dict(color=PALETTE["ink"])))
    style(fig, 300, dict(t=24))
    fig.update_yaxes(showgrid=False, showticklabels=False)
    return fig


def chart_season_heatmap(df: pd.DataFrame, lang: str = "ar") -> go.Figure:
    """Weekday x month-of-year heatmap (seasonality)."""
    if df.empty:
        return _empty(_msg(lang == "ar"), 320)
    names = WEEKDAYS_AR if lang == "ar" else WEEKDAYS_EN
    ct = pd.crosstab(df["full_date"].dt.dayofweek, df["full_date"].dt.month).reindex(index=range(7), columns=range(1, 13), fill_value=0)
    fig = go.Figure(go.Heatmap(z=ct.values, x=[str(i) for i in range(1, 13)], y=names, colorscale=_SCALE, showscale=False,
                               hovertemplate=("اليوم: %{y}<br>الشهر: %{x}<br>البيانات: %{z}<extra></extra>" if lang == "ar"
                                              else "%{y} · month %{x}: %{z}<extra></extra>")))
    style(fig, 320, dict(t=16))
    fig.update_xaxes(showgrid=False, title="الشهر" if lang == "ar" else "Month")
    fig.update_yaxes(autorange="reversed")
    return fig


# ----------------------------------------------------------------- ranking
def chart_ranked_barh(agg_df: pd.DataFrame, y_col: str, x_col: str, color: str = PALETTE["navy"],
                      value_fmt: str = "{:,.0f}", height: int = 340, highlight_map: dict[str, str] | None = None,
                      formatter: Callable[[float], str] | None = None) -> go.Figure:
    if agg_df.empty:
        return _empty("لا توجد بيانات مطابقة", height)
    w = agg_df.copy()
    w[x_col] = pd.to_numeric(w[x_col], errors="coerce").fillna(0)
    w = w.sort_values(x_col).reset_index(drop=True)
    colors = [highlight_map.get(str(v), color) for v in w[y_col]] if highlight_map else color
    labels = [formatter(v) if formatter else value_fmt.format(v) for v in w[x_col]]
    mx = float(w[x_col].max()) if len(w) else 0
    fig = go.Figure(go.Bar(x=w[x_col], y=w[y_col], orientation="h", marker_color=colors, text=labels,
                           textposition="outside", cliponaxis=False, textfont=dict(size=11, color=PALETTE["ink"]),
                           hovertemplate="<b>%{y}</b><br>%{text}<extra></extra>"))
    style(fig, height, dict(t=12, b=24, r=40))
    fig.update_xaxes(range=[0, mx * 1.28 if mx > 0 else 1], showticklabels=False, showgrid=False)
    fig.update_yaxes(categoryorder="array", categoryarray=w[y_col].tolist())
    return fig


def chart_pareto(gov: pd.DataFrame, lang: str = "ar") -> go.Figure:
    """Governorate concentration: bars + cumulative share line."""
    if gov.empty:
        return _empty(_msg(lang == "ar"), 340)
    g = gov.sort_values("releases", ascending=False).head(15).copy()
    tot = gov["releases"].sum()
    g["cum"] = g["releases"].cumsum() / tot * 100
    fig = go.Figure()
    fig.add_bar(x=g["gov_disp"], y=g["releases"], marker_color=PALETTE["navy"], name="البيانات" if lang == "ar" else "Releases")
    fig.add_scatter(x=g["gov_disp"], y=g["cum"], yaxis="y2", mode="lines+markers", name="التراكمي %" if lang == "ar" else "Cumulative %",
                    line=dict(color=PALETTE["ochre"], width=3), marker=dict(size=6))
    style(fig, 340, dict(t=40, b=60))
    fig.update_layout(legend=dict(orientation="h", y=1.12, x=0),
                      yaxis2=dict(overlaying="y", side="right", range=[0, 105], showgrid=False, ticksuffix="%",
                                  tickfont=dict(color=PALETTE["ochre"])))
    fig.update_xaxes(tickangle=-35, showgrid=False)
    fig.update_yaxes(showgrid=True, gridcolor=PALETTE["grid"])
    return fig


def chart_crime_bubble(df: pd.DataFrame, lang: str = "ar") -> go.Figure:
    """Crime profile: volume vs arrests-per-release, bubble = deaths."""
    if df.empty:
        return _empty(_msg(lang == "ar"), 380)
    cc = _col(lang, "crime_label")
    g = df.groupby(cc).agg(n=("incident_key", "count"), arr=("arrested_count", "sum"), dea=("death_count", "sum")).reset_index()
    g = g[g["n"] >= 3]
    g["apr"] = g["arr"] / g["n"]
    fig = go.Figure(go.Scatter(
        x=g["n"], y=g["apr"], mode="markers+text", text=g[cc], textposition="top center",
        textfont=dict(size=10, color=PALETTE["muted_ink"]),
        marker=dict(size=14 + 8 * (g["dea"].clip(lower=0) ** 0.5), color=g["dea"], colorscale=[[0, "#5EEAD4"], [1, "#F28B82"]],
                    opacity=0.85, line=dict(color="#fff", width=0.6), showscale=False),
        hovertemplate="<b>%{text}</b><br>" + ("البيانات" if lang == "ar" else "Releases") + ": %{x}<br>" +
                      ("متوسط الموقوفين" if lang == "ar" else "Arrests/release") + ": %{y:.1f}<extra></extra>"))
    style(fig, 380, dict(t=24, b=48))
    fig.update_xaxes(title="عدد البيانات (الحجم)" if lang == "ar" else "Releases (volume)", type="log")
    fig.update_yaxes(title="متوسط الموقوفين لكل بيان" if lang == "ar" else "Avg arrests / release", showgrid=True, gridcolor=PALETTE["grid"])
    return fig


def chart_operation_divergence(df: pd.DataFrame, lang: str = "ar") -> go.Figure:
    if df.empty:
        return _empty(_msg(lang == "ar"))
    lc = _col(lang, "event_label")
    w = df.copy()
    w["b"] = w["is_campaign"].map({False: "single", True: "campaign"})
    p = w.groupby([lc, "b"])["incident_key"].count().unstack(fill_value=0)
    for c in ("single", "campaign"):
        if c not in p.columns:
            p[c] = 0
    p["t"] = p["single"] + p["campaign"]
    p = p.sort_values("t")
    s_l, c_l = ("وقائع منفردة", "حملات مجمعة") if lang == "ar" else ("Single", "Campaigns")
    fig = go.Figure()
    fig.add_bar(y=p.index, x=p["single"], name=s_l, orientation="h", marker_color=PALETTE["navy"])
    fig.add_bar(y=p.index, x=p["campaign"], name=c_l, orientation="h", marker_color=PALETTE["teal"])
    style(fig, 340, dict(t=46))
    fig.update_layout(barmode="stack", legend=dict(orientation="h", y=1.12, x=0))
    return fig


def chart_crime_event_heatmap(df: pd.DataFrame, lang: str = "ar") -> go.Figure:
    if df.empty:
        return _empty(_msg(lang == "ar"), 400)
    cc, ec = _col(lang, "crime_label"), _col(lang, "event_label")
    top = df[cc].value_counts().head(10).index
    ct = pd.crosstab(df[df[cc].isin(top)][cc], df[df[cc].isin(top)][ec])
    ct = ct.loc[ct.sum(axis=1).sort_values().index]
    fig = go.Figure(go.Heatmap(z=ct.values, x=ct.columns.tolist(), y=ct.index.tolist(),
                               text=[[str(int(v)) if v else "" for v in r] for r in ct.values], texttemplate="%{text}",
                               textfont=dict(size=11, color="#E6EDF7"), colorscale=_SCALE, showscale=False))
    style(fig, 400, dict(t=16, b=56))
    fig.update_xaxes(showgrid=False, tickangle=-18)
    return fig


def chart_gov_crime_heatmap(df: pd.DataFrame, lang: str = "ar", gov_label=lambda g: g) -> go.Figure:
    """Top governorates x top crime categories."""
    d = df[df["governorate"] != "unknown"]
    if d.empty:
        return _empty(_msg(lang == "ar"), 420)
    cc = _col(lang, "crime_label")
    tg = d["governorate"].value_counts().head(12).index
    tc = d[cc].value_counts().head(8).index
    s = d[d["governorate"].isin(tg) & d[cc].isin(tc)]
    ct = pd.crosstab(s["governorate"], s[cc]).reindex(index=tg)
    ct.index = [gov_label(g) for g in ct.index]
    fig = go.Figure(go.Heatmap(z=ct.values, x=ct.columns.tolist(), y=ct.index.tolist(),
                               text=[[str(int(v)) if v else "" for v in r] for r in ct.values], texttemplate="%{text}",
                               textfont=dict(size=10, color="#E6EDF7"), colorscale=_SCALE, showscale=False))
    style(fig, 440, dict(t=16, b=70))
    fig.update_xaxes(showgrid=False, tickangle=-25)
    fig.update_yaxes(autorange="reversed")
    return fig


def chart_sunburst(df: pd.DataFrame, lang: str = "ar") -> go.Figure:
    d = df[df["crime_subcategory"].notna() & ~df["crime_subcategory"].isin(["unknown", "", "None"])]
    if d.empty:
        return _empty(_msg(lang == "ar"), 420)
    cc = _col(lang, "crime_label")
    g = d.groupby([cc, "crime_subcategory"]).size().reset_index(name="n")
    top = g.groupby(cc)["n"].sum().nlargest(8).index
    g = g[g[cc].isin(top)].sort_values("n", ascending=False).groupby(cc).head(5)
    labels, parents, values, colors = [], [], [], []
    for i, c in enumerate(top):
        sub = g[g[cc] == c]
        labels.append(c); parents.append(""); values.append(int(sub["n"].sum())); colors.append(SERIES[i % 8])
        for r in sub.itertuples():
            labels.append(f"{r.crime_subcategory} ‏({c[:6]})"); parents.append(c); values.append(int(r.n)); colors.append(SERIES[i % 8] + "AA")
    fig = go.Figure(go.Sunburst(labels=labels, parents=parents, values=values, branchvalues="total",
                                marker=dict(colors=colors, line=dict(color="#0B1320", width=1)), insidetextorientation="radial",
                                hovertemplate="<b>%{label}</b><br>%{value}<extra></extra>"))
    style(fig, 460, dict(t=10, b=10, l=10, r=10))
    return fig


def chart_lethality_rate(df: pd.DataFrame, lang: str = "ar") -> go.Figure:
    if df.empty:
        return _empty(_msg(lang == "ar"), 320)
    ec = _col(lang, "event_label")
    g = df.groupby(["event_type", ec], as_index=False).agg(d=("death_count", "sum"), n=("incident_key", "count"))
    g["r"] = g["d"] / g["n"].clip(lower=1) * 100
    g = g.sort_values("r")
    colors = [PALETTE["crimson"] if e == "armed_clash" else PALETTE["stone"] for e in g["event_type"]]
    txt = [f" {r.r:.1f} ({int(r.d)}/{int(r.n):,})" for r in g.itertuples()]
    fig = go.Figure(go.Bar(y=g[ec], x=g["r"], orientation="h", marker_color=colors, text=txt, textposition="outside",
                           cliponaxis=False, textfont=dict(size=11, color=PALETTE["ink"])))
    style(fig, 320, dict(t=16, b=28))
    fig.update_xaxes(range=[0, float(g["r"].max()) * 1.75 if g["r"].max() > 0 else 1], showgrid=False, showticklabels=False)
    return fig


def chart_items_trend(items_dt: pd.DataFrame, lang: str = "ar") -> go.Figure:
    """Quarterly seized-item records by category (items must carry full_date + item_category_xx)."""
    if items_dt.empty:
        return _empty(_msg(lang == "ar"), 340)
    ic = f"item_category_{'ar' if lang == 'ar' else 'bi'}"
    w = items_dt.copy()
    w["q"] = w["full_date"].dt.to_period("Q").astype(str)
    tops = w[ic].value_counts().head(5).index
    w = w[w[ic].isin(tops)]
    p = w.groupby(["q", ic]).size().unstack(fill_value=0).sort_index()
    fig = go.Figure()
    for i, c in enumerate(p.columns):
        fig.add_bar(x=p.index, y=p[c], name=c, marker_color=SERIES[i % 8])
    style(fig, 340, dict(t=20, b=60))
    fig.update_layout(barmode="stack", legend=dict(orientation="h", y=-0.25))
    return fig


# ----------------------------------------------------------------- map
def chart_egypt_map(gov_summary: pd.DataFrame, metric_col: str, metric_label: str, color: str, value_fmt: str,
                    height: int = 450, lang: str = "ar") -> go.Figure:
    if gov_summary.empty:
        return _empty("لا توجد محافظات على الخريطة", height)
    w = gov_summary.copy()
    w[metric_col] = pd.to_numeric(w[metric_col], errors="coerce").fillna(0.0)
    mx = float(w[metric_col].max())
    sizes = [10 + 34 * math.sqrt(v / mx) if mx > 0 else 12 for v in w[metric_col]]
    vals = [fmt_egp(v, lang=lang) if metric_col == "financial" else value_fmt.format(v) for v in w[metric_col]]
    cd = list(zip(w["gov_disp"], vals, w["releases"].astype(int), w["arrests"].astype(int), w["deaths"].astype(int)))
    tpl = ("<b>%{customdata[0]}</b><br>" + metric_label + ": %{customdata[1]}<br>" +
           ("البيانات: %{customdata[2]:,}<br>الموقوفون: %{customdata[3]:,}<br>الوفيات: %{customdata[4]:,}" if lang == "ar"
            else "Releases: %{customdata[2]:,}<br>Arrests: %{customdata[3]:,}<br>Deaths: %{customdata[4]:,}") + "<extra></extra>")
    fig = go.Figure(go.Scattermap(lat=w["lat"], lon=w["lon"], mode="markers",
                                  marker=dict(size=sizes, color=color, opacity=0.78), customdata=cd, hovertemplate=tpl))
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=6, b=0), paper_bgcolor="rgba(0,0,0,0)",
                      map=dict(style="carto-darkmatter", center=dict(lat=26.9, lon=30.8), zoom=5.1),
                      hoverlabel=dict(bgcolor="#0B1320", font=dict(family=_FONT, color="#E6EDF7")))
    return fig


def chart_donut(df: pd.DataFrame, col: str, centre: str = "", top: int = 7) -> go.Figure:
    """Donut of category shares with the total in the centre."""
    if df.empty:
        return _empty("لا توجد بيانات", 300)
    v = df[col].value_counts()
    if len(v) > top:
        v = pd.concat([v.head(top), pd.Series({"…": v.iloc[top:].sum()})])
    fig = go.Figure(go.Pie(labels=v.index, values=v.values, hole=0.62, sort=False, textinfo="percent",
                           marker=dict(colors=SERIES + [PALETTE["stone"]], line=dict(color="#0B1320", width=3)),
                           textfont=dict(color="#0B1320", size=11), hovertemplate="<b>%{label}</b><br>%{value:,} (%{percent})<extra></extra>"))
    fig.add_annotation(text=f"<b>{int(v.sum()):,}</b><br><span style='font-size:11px;color:#93A4BD'>{centre}</span>", showarrow=False,
                       font=dict(size=22, color="#fff"))
    style(fig, 340, dict(t=10, b=10, l=10, r=10))
    fig.update_layout(legend=dict(orientation="h", y=-0.05, font=dict(size=10)))
    return fig
