import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


def compute_kpis(df: pd.DataFrame) -> dict:
    total_revenue = float(df["Revenue"].sum())
    total_profit = float(df["Profit"].sum())
    total_units = int(df["Quantity_Sold"].sum())
    margin_pct = (total_profit / total_revenue * 100.0) if total_revenue else 0.0

    return {
        "total_revenue": total_revenue,
        "total_profit": total_profit,
        "total_units": total_units,
        "margin_pct": margin_pct,
    }


def build_inventory_report(df: pd.DataFrame, alert_days: int = 5) -> pd.DataFrame:
    """بناء تقرير المخزون، معدل البيع اليومي، الأيام المتبقية، وحالة الصنف."""
    date_span = max(1, (df["Date"].max() - df["Date"].min()).days + 1)

    inv = (
        df.groupby(["Product", "Category"], as_index=False)
        .agg(
            Units_Sold=("Quantity_Sold", "sum"),
            Current_Stock=("Current_Stock", "last"),
            Total_Revenue=("Revenue", "sum"),
            Total_Profit=("Profit", "sum"),
        )
    )

    inv["Daily_Avg_Sales"] = (inv["Units_Sold"] / date_span).round(2)
    inv["Days_Left"] = np.where(
        inv["Daily_Avg_Sales"] > 0,
        (inv["Current_Stock"] / inv["Daily_Avg_Sales"]).round(1),
        999.0,
    )

    def _status(row):
        if row["Units_Sold"] <= 5:
            return "راكدة"
        if row["Days_Left"] <= alert_days:
            return "نفاد قريب"
        return "مستقرة"

    def _action(row):
        if row["Status"] == "نفاد قريب":
            recommended = max(10, int(np.ceil(row["Daily_Avg_Sales"] * 14 - row["Current_Stock"])))
            return f"اطلب تقريباً {recommended} وحدة"
        if row["Status"] == "راكدة":
            return "عرض ترويجي أو تقليل الشراء"
        return "مراقبة طبيعية"

    inv["Status"] = inv.apply(_status, axis=1)
    inv["Recommended_Action"] = inv.apply(_action, axis=1)

    return inv.sort_values(["Days_Left", "Total_Profit"], ascending=[True, False])


def forecast_next_week(df: pd.DataFrame, horizon_days: int = 7) -> pd.DataFrame:
    """توقع الإيرادات اليومية للأيام القادمة باستخدام انحدار خطي بسيط."""
    daily = df.groupby("Date", as_index=False)["Revenue"].sum().sort_values("Date")
    if len(daily) < 5:
        return pd.DataFrame(columns=["Date", "Predicted_Revenue", "Type"])

    daily["t"] = np.arange(len(daily))
    model = LinearRegression()
    model.fit(daily[["t"]], daily["Revenue"])

    future_t = np.arange(len(daily), len(daily) + horizon_days)
    future_dates = pd.date_range(
        start=daily["Date"].max() + pd.Timedelta(days=1),
        periods=horizon_days,
    )
    preds = np.clip(model.predict(future_t.reshape(-1, 1)), 0, None)

    hist_part = pd.DataFrame(
        {
            "Date": daily["Date"],
            "Revenue": daily["Revenue"],
            "Type": "فعلي",
        }
    )
    pred_part = pd.DataFrame(
        {
            "Date": future_dates,
            "Revenue": np.round(preds, 2),
            "Type": "متوقع",
        }
    )
    return pd.concat([hist_part, pred_part], ignore_index=True)


def add_abc_classification(report_df: pd.DataFrame) -> pd.DataFrame:
    """تصنيف الأصناف ABC حسب مساهمتها في صافي الربح."""
    df = report_df.copy().sort_values("Total_Profit", ascending=False)
    total_profit = df["Total_Profit"].clip(lower=0).sum()
    if total_profit <= 0:
        df["ABC_Class"] = "C"
        return df

    cum_share = df["Total_Profit"].clip(lower=0).cumsum() / total_profit
    df["ABC_Class"] = np.where(cum_share <= 0.70, "A", np.where(cum_share <= 0.90, "B", "C"))
    return df


def simulate_pricing_impact(df: pd.DataFrame, price_change_pct: float, demand_elasticity: float = -1.2) -> dict:
    """محاكاة أثر تغيير السعر على الإيرادات والربح."""
    base_rev = float(df["Revenue"].sum())
    base_profit = float(df["Profit"].sum())
    base_units = float(df["Quantity_Sold"].sum())

    price_factor = 1.0 + (price_change_pct / 100.0)
    units_factor = max(0.1, 1.0 + (price_change_pct / 100.0) * demand_elasticity)

    sim_rev = base_rev * price_factor * units_factor
    sim_cost = float(df["Cost"].sum()) * units_factor
    sim_profit = sim_rev - sim_cost

    return {
        "sim_revenue": sim_rev,
        "sim_profit": sim_profit,
        "sim_units": int(round(base_units * units_factor)),
        "profit_delta": sim_profit - base_profit,
    }


def build_supplier_order_draft(report_df: pd.DataFrame) -> str:
    """توليد مسودة طلب شراء للأصناف ذات النفاد القريب."""
    urgent = report_df[report_df["Status"] == "نفاد قريب"]
    if urgent.empty:
        return "لا توجد أصناف حرجة تتطلب طلباً عاجلاً حالياً."

    lines = ["مسودة طلب تزويد عاجل:", "------------------------"]
    for _, row in urgent.iterrows():
        lines.append(
            f"- {row['Product']} | المتبقي: {row['Current_Stock']} | الأيام المتبقية: {row['Days_Left']} | الإجراء: {row['Recommended_Action']}"
        )
    return "\n".join(lines)