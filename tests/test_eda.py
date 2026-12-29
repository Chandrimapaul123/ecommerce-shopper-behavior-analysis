from pathlib import Path
from src.analyze import run_analysis


def test_shopper_eda():
    root = Path(__file__).resolve().parent.parent
    res = run_analysis(root)
    assert res["rows"] == 3600
    assert res["missing_values"] == 0
    assert res["loyalty_conversion_pct"] > res["guest_conversion_pct"]
    assert res["buyer_median_dwell_sec"] > res["non_buyer_median_dwell_sec"]
    for fname in [
        "summary.json",
        "conversion_funnel.csv",
        "device_channel_conversion.csv",
        "loyalty_segment_summary.csv",
        "shopper_conversion_funnel.png",
        "shopper_device_channel_heatmap.png",
        "shopper_dwell_loyalty_aov.png",
    ]:
        assert (root / "outputs" / fname).exists()
