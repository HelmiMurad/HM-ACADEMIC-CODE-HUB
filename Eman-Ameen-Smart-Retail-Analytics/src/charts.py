import pandas as pd
import plotly.express as px


def _theme_config(dark_mode: bool):
    if dark_mode:
        return {
            "template": "plotly_dark",
            "paper_bgcolor": "rgba(15, 23, 42, 0.55)",
            "plot_bgcolor": "rgba(15, 23, 42, 0.35)",
            "font_color": "#e2e8f0",
            "colors": ["#38bdf8", "#34d399", "#f59e0b"],
        }
    return {
        "template": "plotly_white",
        "paper_bgcolor": "rgba(255, 255, 255, 0.85)",
        "plot_bgcolor": "rgba(248, 250, 252, 0.9)",
        "font_color": "#0f172a",
        "colors": ["#2563eb", "#059669", "#d97706"],
    }


def trend_chart(df: pd.DataFrame, dark_mode: bool = True):
    cfg = _theme_config(dark_mode)
    daily = df.groupby("Date", as_index=False)[["Revenue", "Profit"]].sum()
    fig = px.area(
        daily,
        x="Date",
        y=["Revenue", "Profit"],
        title="تطور المبيعات والربح اليومي",
        labels={"value": "القيمة", "Date": "التاريخ", "variable": "المؤشر"},
        color_discrete_sequence=cfg["colors"][:2],
    )
    fig.update_layout(
        template=cfg["template"],
        paper_bgcolor=cfg["paper_bgcolor"],
        plot_bgcolor=cfg["plot_bgcolor"],
        font=dict(color=cfg["font_color"]),
        hovermode="x unified",
        height=380,
        margin=dict(l=16, r=16, t=52, b=16),
    )
    return fig


def profit_by_product_chart(df: pd.DataFrame, dark_mode: bool = True):
    cfg = _theme_config(dark_mode)
    by_prod = (
        df.groupby("Product", as_index=False)["Profit"]
        .sum()
        .sort_values("Profit", ascending=True)
    )
    fig = px.bar(
        by_prod,
        x="Profit",
        y="Product",
        orientation="h",
        title="صافي الربح حسب المنتج",
        labels={"Profit": "صافي الربح", "Product": "المنتج"},
        color="Profit",
        color_continuous_scale="Tealgrn" if dark_mode else "Blues",
    )
    fig.update_layout(
        template=cfg["template"],
        paper_bgcolor=cfg["paper_bgcolor"],
        plot_bgcolor=cfg["plot_bgcolor"],
        font=dict(color=cfg["font_color"]),
        height=380,
        margin=dict(l=16, r=16, t=52, b=16),
        coloraxis_showscale=False,
    )
    return fig


def forecast_chart(forecast_df: pd.DataFrame, dark_mode: bool = True):
    cfg = _theme_config(dark_mode)
    fig = px.line(
        forecast_df,
        x="Date",
        y="Revenue",
        color="Type",
        title="المبيعات الفعلية والتوقع للأيام القادمة",
        labels={"Date": "التاريخ", "Revenue": "الإيرادات", "Type": "الحالة"},
        color_discrete_sequence=cfg["colors"],
    )
    fig.update_traces(line=dict(width=3))
    fig.update_layout(
        template=cfg["template"],
        paper_bgcolor=cfg["paper_bgcolor"],
        plot_bgcolor=cfg["plot_bgcolor"],
        font=dict(color=cfg["font_color"]),
        hovermode="x unified",
        height=390,
        margin=dict(l=16, r=16, t=52, b=16),
    )
    return fig


def abc_profit_chart(abc_df: pd.DataFrame, dark_mode: bool = True):
    cfg = _theme_config(dark_mode)
    fig = px.bar(
        abc_df.sort_values("Total_Profit", ascending=True),
        x="Total_Profit",
        y="Product",
        color="ABC_Class",
        orientation="h",
        title="تصنيف الربحية ABC (A ذهبي / B متوسط / C راكد أو منخفض)",
        labels={"Total_Profit": "صافي الربح", "Product": "المنتج", "ABC_Class": "الفئة"},
        color_discrete_map={"A": "#10b981", "B": "#38bdf8", "C": "#f59e0b"},
    )
    fig.update_layout(
        template=cfg["template"],
        paper_bgcolor=cfg["paper_bgcolor"],
        plot_bgcolor=cfg["plot_bgcolor"],
        font=dict(color=cfg["font_color"]),
        height=410,
        margin=dict(l=16, r=16, t=52, b=16),
    )
    return fig