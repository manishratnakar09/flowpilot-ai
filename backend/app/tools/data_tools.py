from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd


def _detect_column(columns: List[str], candidates: List[str]) -> Optional[str]:
    lower_map = {c.lower().strip(): c for c in columns}
    for cand in candidates:
        if cand in lower_map:
            return lower_map[cand]
    for col in columns:
        cl = col.lower()
        for cand in candidates:
            if cand in cl:
                return col
    return None


def load_tabular_file(file_path: str) -> pd.DataFrame:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {path.name}")
    suffix = path.suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(path)
    elif suffix in {".xlsx", ".xls"}:
        df = pd.read_excel(path, engine="openpyxl" if suffix == ".xlsx" else None)
    else:
        raise ValueError(f"Unsupported tabular format: {suffix}. Use .csv or .xlsx.")
    if df.empty:
        raise ValueError("Uploaded dataset contains 0 rows.")
    df.columns = [str(c).strip() for c in df.columns]
    return df


def analyze_business_dataset(file_path: str) -> Dict[str, Any]:
    """Deterministic Pandas analysis for CSV/Excel business & sales reports.

    Produces verified KPIs, top-performing products, regional breakdowns,
    time-series trends, status distribution, anomalies, and Recharts-ready JSON.
    """
    df = load_tabular_file(file_path)
    cols = list(df.columns)

    product_col = _detect_column(cols, ["product", "item", "sku", "service", "plan", "name"])
    revenue_col = _detect_column(cols, ["revenue_inr", "revenue", "sales", "amount", "total", "gmv"])
    profit_col = _detect_column(cols, ["profit_inr", "profit", "margin_amount", "net_income"])
    units_col = _detect_column(cols, ["units_sold", "units", "quantity", "qty", "count"])
    region_col = _detect_column(cols, ["region", "territory", "state", "city", "zone", "country"])
    date_col = _detect_column(cols, ["order_date", "date", "month", "created_at", "timestamp"])
    status_col = _detect_column(cols, ["status", "stage", "order_status"])
    category_col = _detect_column(cols, ["category", "segment", "type", "department"])

    # Clean numeric columns
    numeric_cols = []
    for c in [revenue_col, profit_col, units_col]:
        if c:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0.0)
            numeric_cols.append(c)

    # Filter refunded if status column exists for net-realized view while keeping total counts
    status_breakdown: List[Dict[str, Any]] = []
    active_df = df.copy()
    if status_col:
        counts = df[status_col].astype(str).value_counts().to_dict()
        status_breakdown = [{"status": k, "count": int(v)} for k, v in counts.items()]
        non_refund = df[~df[status_col].astype(str).str.lower().str.contains("refund|cancel", na=False)]
        if not non_refund.empty:
            active_df = non_refund

    kpis: Dict[str, Any] = {
        "total_rows": int(len(df)),
        "active_rows": int(len(active_df)),
        "total_columns": int(len(cols)),
        "missing_cells": int(df.isna().sum().sum()),
    }
    if revenue_col:
        total_rev = float(active_df[revenue_col].sum())
        avg_rev = float(active_df[revenue_col].mean())
        kpis["total_revenue"] = round(total_rev, 2)
        kpis["average_order_value"] = round(avg_rev, 2)
        kpis["gross_revenue_including_refunds"] = round(float(df[revenue_col].sum()), 2)
    if profit_col:
        total_profit = float(active_df[profit_col].sum())
        kpis["total_profit"] = round(total_profit, 2)
        if revenue_col and kpis.get("total_revenue", 0) > 0:
            kpis["profit_margin_pct"] = round((total_profit / kpis["total_revenue"]) * 100, 2)
    if units_col:
        kpis["total_units_sold"] = int(active_df[units_col].sum())

    # Top-performing products
    top_products: List[Dict[str, Any]] = []
    if product_col and revenue_col:
        agg_spec: Dict[str, str] = {revenue_col: "sum"}
        if units_col:
            agg_spec[units_col] = "sum"
        if profit_col:
            agg_spec[profit_col] = "sum"
        grouped = active_df.groupby(product_col, as_index=False).agg(agg_spec)
        grouped = grouped.sort_values(revenue_col, ascending=False)
        for _, row in grouped.head(10).iterrows():
            entry: Dict[str, Any] = {
                "product": str(row[product_col]),
                "revenue": round(float(row[revenue_col]), 2),
            }
            if units_col:
                entry["units"] = int(row[units_col])
            if profit_col:
                entry["profit"] = round(float(row[profit_col]), 2)
            if kpis.get("total_revenue", 0) > 0:
                entry["revenue_share_pct"] = round((entry["revenue"] / kpis["total_revenue"]) * 100, 2)
            top_products.append(entry)

    # Regional breakdown
    regional_breakdown: List[Dict[str, Any]] = []
    if region_col and revenue_col:
        reg_df = active_df.groupby(region_col, as_index=False)[revenue_col].sum().sort_values(revenue_col, ascending=False)
        for _, row in reg_df.iterrows():
            val = round(float(row[revenue_col]), 2)
            regional_breakdown.append({
                "region": str(row[region_col]),
                "revenue": val,
                "share_pct": round((val / kpis["total_revenue"]) * 100, 2) if kpis.get("total_revenue", 0) else 0.0,
            })

    # Category breakdown
    category_breakdown: List[Dict[str, Any]] = []
    if category_col and revenue_col:
        cat_df = active_df.groupby(category_col, as_index=False)[revenue_col].sum().sort_values(revenue_col, ascending=False)
        for _, row in cat_df.iterrows():
            category_breakdown.append({
                "category": str(row[category_col]),
                "revenue": round(float(row[revenue_col]), 2),
            })

    # Time-series trend (monthly or daily)
    trend_series: List[Dict[str, Any]] = []
    if date_col and revenue_col:
        ts_df = active_df.copy()
        ts_df["_dt"] = pd.to_datetime(ts_df[date_col], errors="coerce")
        ts_df = ts_df.dropna(subset=["_dt"])
        if not ts_df.empty:
            span_days = (ts_df["_dt"].max() - ts_df["_dt"].min()).days
            freq = "W" if span_days <= 120 else "M"
            ts_df["_period"] = ts_df["_dt"].dt.to_period(freq).astype(str)
            grp_spec = {revenue_col: "sum"}
            if profit_col:
                grp_spec[profit_col] = "sum"
            trend_grp = ts_df.groupby("_period", as_index=False).agg(grp_spec).sort_values("_period")
            for _, row in trend_grp.iterrows():
                pt: Dict[str, Any] = {
                    "period": str(row["_period"]),
                    "revenue": round(float(row[revenue_col]), 2),
                }
                if profit_col:
                    pt["profit"] = round(float(row[profit_col]), 2)
                trend_series.append(pt)

    # Anomaly detection (IQR outliers on revenue)
    anomalies: List[str] = []
    if revenue_col and len(active_df) >= 8:
        q1 = float(active_df[revenue_col].quantile(0.25))
        q3 = float(active_df[revenue_col].quantile(0.75))
        iqr = q3 - q1
        upper = q3 + 1.5 * iqr
        outliers = active_df[active_df[revenue_col] > upper]
        if len(outliers) > 0:
            anomalies.append(
                f"Detected {len(outliers)} high-value outlier transactions exceeding {round(upper, 2):,}."
            )
    if status_col:
        refund_count = int(df[status_col].astype(str).str.lower().str.contains("refund|cancel", na=False).sum())
        if refund_count > 0:
            pct = round((refund_count / len(df)) * 100, 1)
            anomalies.append(f"{refund_count} orders ({pct}%) are marked refunded/cancelled and excluded from net KPIs.")
    if kpis["missing_cells"] > 0:
        anomalies.append(f"Dataset has {kpis['missing_cells']} missing cells that may require upstream data cleaning.")

    # Fallback generic summary if columns don't match sales schema
    generic_stats: Dict[str, Any] = {}
    if not revenue_col:
        num_df = df.select_dtypes(include="number")
        for col in num_df.columns[:6]:
            generic_stats[col] = {
                "mean": round(float(num_df[col].mean()), 2),
                "min": round(float(num_df[col].min()), 2),
                "max": round(float(num_df[col].max()), 2),
                "sum": round(float(num_df[col].sum()), 2),
            }

    return {
        "detected_columns": {
            "product": product_col,
            "revenue": revenue_col,
            "profit": profit_col,
            "units": units_col,
            "region": region_col,
            "date": date_col,
            "status": status_col,
            "category": category_col,
        },
        "kpis": kpis,
        "top_products": top_products,
        "regional_breakdown": regional_breakdown,
        "category_breakdown": category_breakdown,
        "status_breakdown": status_breakdown,
        "trend_series": trend_series,
        "anomalies": anomalies,
        "generic_numeric_stats": generic_stats,
        "charts": {
            "top_products_bar": top_products[:6],
            "regional_pie": regional_breakdown,
            "trend_line": trend_series,
            "status_distribution": status_breakdown,
        },
    }
