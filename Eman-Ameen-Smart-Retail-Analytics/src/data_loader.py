import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "Date",
    "Product",
    "Category",
    "Quantity_Sold",
    "Cost_Price",
    "Selling_Price",
    "Current_Stock",
]

# مرادفات شائعة للأعمدة (إنجليزي + عربي)
COLUMN_ALIASES = {
    "Date": ["date", "order_date", "sale_date", "day", "التاريخ", "تاريخ"],
    "Product": ["product", "product_name", "item", "item_name", "name", "المنتج", "اسم المنتج", "الصنف"],
    "Category": ["category", "group", "type", "dept", "الفئة", "التصنيف", "القسم"],
    "Quantity_Sold": ["quantity_sold", "qty", "quantity", "units", "units_sold", "sold", "الكمية", "المباع", "الكمية المباعة"],
    "Cost_Price": ["cost_price", "cost", "unit_cost", "buy_price", "التكلفة", "سعر التكلفة", "سعر الشراء"],
    "Selling_Price": ["selling_price", "price", "unit_price", "sale_price", "السعر", "سعر البيع"],
    "Current_Stock": ["current_stock", "stock", "inventory", "qty_left", "available", "المخزون", "المخزون الحالي", "المتبقي"],
}


def generate_sample_data(seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=30, freq="D")
    catalog = [
        ("ماء معدني 600مل", "مشروبات", 1.0, 1.8, 120),
        ("عصير برتقال", "مشروبات", 2.5, 4.0, 45),
        ("حليب طازج", "ألبان", 4.0, 6.0, 28),
        ("أرز بسمتي 5كجم", "مواد غذائية", 28.0, 36.0, 35),
        ("قهوة مطحونة", "مشروبات", 15.0, 24.0, 14),
        ("مناديل ورقية", "منظفات", 3.0, 5.5, 110),
        ("بسكويت شاي", "حلويات", 2.0, 3.5, 85),
    ]

    rows = []
    for dt in dates:
        for product, category, cost, price, base_stock in catalog:
            sold = int(max(0, rng.poisson(lam=18 if cost < 5 else 8)))
            rows.append(
                {
                    "Date": dt,
                    "Product": product,
                    "Category": category,
                    "Quantity_Sold": sold,
                    "Cost_Price": cost,
                    "Selling_Price": price,
                    "Current_Stock": max(0, int(base_stock - sold * 0.4)),
                }
            )
    return _prepare_dataframe(pd.DataFrame(rows))


def _normalize_col_name(col: str) -> str:
    return str(col).strip().lower().replace("-", "_").replace("  ", " ")


def _map_columns(df: pd.DataFrame) -> pd.DataFrame:
    renamed = {}
    existing_norm = {c: _normalize_col_name(c) for c in df.columns}

    for standard_name, aliases in COLUMN_ALIASES.items():
        if standard_name in df.columns:
            continue
        aliases_norm = {_normalize_col_name(a) for a in aliases}
        for raw_col, norm_col in existing_norm.items():
            if norm_col in aliases_norm and raw_col not in renamed:
                renamed[raw_col] = standard_name
                break

    if renamed:
        df = df.rename(columns=renamed)
    return df


def _prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Product"] = df["Product"].astype(str).str.strip()
    df["Category"] = df["Category"].fillna("عام").astype(str).str.strip()

    for col in ["Quantity_Sold", "Cost_Price", "Selling_Price", "Current_Stock"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df = df.dropna(subset=["Date"])
    df = df[df["Product"] != ""]
    df["Revenue"] = df["Quantity_Sold"] * df["Selling_Price"]
    df["Cost"] = df["Quantity_Sold"] * df["Cost_Price"]
    df["Profit"] = df["Revenue"] - df["Cost"]
    return df.sort_values("Date").reset_index(drop=True)


def load_sales_data(uploaded_file=None) -> pd.DataFrame:
    if uploaded_file is None:
        return generate_sample_data()

    filename = uploaded_file.name.lower()
    if filename.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    elif filename.endswith((".xlsx", ".xls")):
        df = pd.read_excel(uploaded_file)
    else:
        raise ValueError("صيغة الملف غير مدعومة. ارفع ملف CSV أو Excel فقط.")

    df = _map_columns(df)

    # أعمدة افتراضية آمنة إذا لم تكن موجودة في ملف المستخدم
    if "Category" not in df.columns:
        df["Category"] = "عام"
    if "Current_Stock" not in df.columns:
        df["Current_Stock"] = 0
    if "Cost_Price" not in df.columns and "Selling_Price" in df.columns:
        df["Cost_Price"] = df["Selling_Price"] * 0.7

    missing = [c for c in ["Date", "Product", "Quantity_Sold", "Selling_Price"] if c not in df.columns]
    if missing:
        raise ValueError(
            "الملف ينقصه أعمدة أساسية: "
            + ", ".join(missing)
            + ". تأكد من وجود (التاريخ، المنتج، الكمية، السعر) أو ما يقابلها بالإنجليزية."
        )

    return _prepare_dataframe(df)