from pathlib import Path
import pandas as pd
import pytest
from app.tools.data_tools import analyze_business_dataset

SAMPLE_CSV = Path(__file__).resolve().parents[2] / "sample_data" / "q4_2026_sales_report.csv"


def test_analyze_sample_sales_csv():
    result = analyze_business_dataset(str(SAMPLE_CSV))
    assert result["kpis"]["total_rows"] == 120
    assert result["kpis"]["total_revenue"] > 0
    assert result["kpis"]["total_profit"] > 0
    assert 0 < result["kpis"]["profit_margin_pct"] < 100
    assert len(result["top_products"]) >= 1
    assert len(result["regional_breakdown"]) >= 1
    assert len(result["trend_series"]) >= 1
    assert "top_products_bar" in result["charts"]


def test_analyze_excel_roundtrip(tmp_path):
    df = pd.read_csv(SAMPLE_CSV)
    xlsx_path = tmp_path / "sales_test.xlsx"
    df.to_excel(xlsx_path, index=False)
    result = analyze_business_dataset(str(xlsx_path))
    assert result["kpis"]["total_rows"] == 120
    assert result["top_products"][0]["product"]


def test_unsupported_extension_raises(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError):
        analyze_business_dataset(str(bad))
