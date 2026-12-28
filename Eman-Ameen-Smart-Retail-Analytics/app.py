import streamlit as st

from src.analytics import (
    add_abc_classification,
    build_inventory_report,
    build_supplier_order_draft,
    compute_kpis,
    forecast_next_week,
    simulate_pricing_impact,
)
from src.charts import (
    abc_profit_chart,
    forecast_chart,
    profit_by_product_chart,
    trend_chart,
)
from src.data_loader import load_sales_data

st.set_page_config(
    page_title="Smart Retail Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

app_bg = "#0f172a"
surface = "#1e293b"
border = "#334155"
text = "#f1f5f9"
accent = "#38bdf8"

st.markdown(
    f"""
    <style>
        .stApp {{
            background-color: {app_bg};
            color: {text};
        }}
        .rtl-wrap {{
            direction: rtl;
            text-align: right;
        }}
        .clean-header {{
            background: {surface};
            border: 1px solid {border};
            border-radius: 14px;
            padding: 18px 22px;
            margin-bottom: 18px;
        }}
        .clean-header h1 {{
            margin: 0;
            font-size: 1.55rem;
            font-weight: 700;
            color: {text};
        }}
        div[data-testid="stMetric"] {{
            background: {surface};
            border: 1px solid {border};
            border-radius: 14px;
            padding: 14px 16px;
        }}
        button[data-baseweb="tab"] {{
            font-weight: 600;
            padding: 8px 14px;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            color: {accent} !important;
            border-bottom: 2px solid {accent} !important;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="rtl-wrap clean-header">
        <h1>منصة تحليل المبيعات والتنبؤ بالنواقص</h1>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.header("إعدادات النظام")
uploaded_file = st.sidebar.file_uploader("ارفع ملف CSV أو Excel", type=["csv", "xlsx", "xls"])
alert_days = st.sidebar.slider("حد التنبيه لنفاد المخزون (أيام)", 2, 14, 5)
horizon_days = st.sidebar.slider("أيام التوقع المستقبلية", 3, 21, 7)

try:
    df = load_sales_data(uploaded_file)
except Exception as exc:
    st.error(f"خطأ في البيانات: {exc}")
    st.stop()

categories = ["الكل"] + sorted(df["Category"].dropna().unique().tolist())
selected_category = st.sidebar.selectbox("تصفية حسب الفئة", categories)
if selected_category != "الكل":
    df = df[df["Category"] == selected_category].copy()

if df.empty:
    st.warning("لا توجد بيانات مطابقة للفلتر المختار.")
    st.stop()

kpis = compute_kpis(df)
c1, c2, c3, c4 = st.columns(4)
c1.metric("إجمالي المبيعات", f"{kpis['total_revenue']:,.2f}")
c2.metric("صافي الربح", f"{kpis['total_profit']:,.2f}")
c3.metric("الكميات المباعة", f"{kpis['total_units']:,}")
c4.metric("هامش الربح", f"{kpis['margin_pct']:.1f}%")

st.write("")

tab1, tab2, tab3, tab4 = st.tabs(
    ["لوحة التحليل", "المخزون والنواقص", "التوقع الذكي", "تصنيف الربحية والمحاكاة"]
)

report_df = build_inventory_report(df, alert_days=alert_days)
abc_df = add_abc_classification(report_df)

arabic_cols = {
    "Product": "المنتج",
    "Category": "الفئة",
    "Units_Sold": "المباع",
    "Current_Stock": "المخزون الحالي",
    "Total_Revenue": "الإيرادات",
    "Total_Profit": "صافي الربح",
    "Daily_Avg_Sales": "متوسط البيع اليومي",
    "Days_Left": "المتبقي (أيام)",
    "Status": "الحالة",
    "Recommended_Action": "الإجراء المقترح",
    "ABC_Class": "فئة الربح",
}
display_df = abc_df.rename(columns=arabic_cols)

with tab1:
    st.caption("نظرة سريعة على حركة المبيعات اليومية وأكثر المنتجات مساهمة في الربح.")
    col_l, col_r = st.columns([1.35, 1])
    col_l.plotly_chart(trend_chart(df, dark_mode=True), use_container_width=True)
    col_r.plotly_chart(profit_by_product_chart(df, dark_mode=True), use_container_width=True)

with tab2:
    st.caption("الأصناف التي تحتاج إعادة طلب قبل النفاد، مع نص جاهز لإرساله للمورد.")
    critical_count = int((report_df["Status"] == "نفاد قريب").sum())
    stagnant_count = int((report_df["Status"] == "راكدة").sum())

    m1, m2 = st.columns(2)
    m1.metric("منتجات على وشك النفاد", critical_count)
    m2.metric("منتجات راكدة", stagnant_count)

    st.dataframe(display_df, use_container_width=True, hide_index=True)
    st.text_area(
        "مسودة طلب التزويد للمورد",
        value=build_supplier_order_draft(report_df),
        height=150,
    )

    csv_bytes = display_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="تحميل التقرير (CSV)",
        data=csv_bytes,
        file_name="inventory_recommendations.csv",
        mime="text/csv",
    )

with tab3:
    st.caption("تقدير مبدئي للإيرادات للأيام القادمة بناءً على المسار التاريخي.")
    forecast_df = forecast_next_week(df, horizon_days=horizon_days)
    if forecast_df.empty:
        st.info("نحتاج إلى 5 أيام بيانات على الأقل لإخراج توقع موثوق.")
    else:
        st.plotly_chart(forecast_chart(forecast_df, dark_mode=True), use_container_width=True)

with tab4:
    st.caption("تصنيف الأصناف حسب الربح (A الأعلى، B متوسط، C الأقل) وتجربة أثر تغيير السعر.")
    st.plotly_chart(abc_profit_chart(abc_df, dark_mode=True), use_container_width=True)
    price_pct = st.slider("تجربة تغيير السعر (%)", -25, 25, 0)
    sim = simulate_pricing_impact(df, price_change_pct=price_pct)

    s1, s2, s3 = st.columns(3)
    s1.metric("الإيراد المتوقع", f"{sim['sim_revenue']:,.2f}")
    s2.metric("الربح المتوقع", f"{sim['sim_profit']:,.2f}", delta=f"{sim['profit_delta']:+,.2f}")
    s3.metric("الكميات التقديرية", f"{sim['sim_units']:,}")