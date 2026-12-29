# E-Commerce Shopper Behavior Analysis

> **The Manhattan Project · Data Science & EDA Portfolio — EDA Project 3**

Session-level funnel & behavioral analytics across **3,600 e-commerce shopping sessions**, evaluating bounce and cart abandonment drop-offs, device × traffic-source conversion heatmaps, dwell-time separation, and loyalty AOV lift.

## Verified Key Findings & Metrics

| Metric | Value |
|---|---|
| Rows | `3600` |
| Columns | `17` |
| Missing Values | `0` |
| Overall Conversion Rate Pct | `27.08` |
| Bounce Rate Pct | `26.39` |
| Cart Abandonment Overall Pct | `49.19` |
| Loyalty Conversion Pct | `35.44` |
| Guest Conversion Pct | `22.73` |
| Loyalty Aov Usd | `130.79` |
| Guest Aov Usd | `103.60` |
| Buyer Median Dwell Sec | `308.00` |
| Non Buyer Median Dwell Sec | `201.00` |
| Dwell Mannwhitney P | `4.02e-91` |
| Device Chi2 P | `3.56e-27` |

## Visualizations

![Shopper Conversion Funnel](outputs/shopper_conversion_funnel.png)

![Shopper Device Channel Heatmap](outputs/shopper_device_channel_heatmap.png)

![Shopper Dwell Loyalty Aov](outputs/shopper_dwell_loyalty_aov.png)

## Project Structure

```text
├── data/ecommerce_shopper_behavior.csv
├── notebooks/ecommerce_shopper_behavior_eda.ipynb
├── outputs/
│   ├── conversion_funnel.csv
│   ├── device_channel_conversion.csv
│   ├── loyalty_segment_summary.csv
│   ├── shopper_conversion_funnel.png
│   ├── shopper_device_channel_heatmap.png
│   ├── shopper_dwell_loyalty_aov.png
│   └── summary.json
├── src/
│   ├── __init__.py
│   ├── generate_data.py
│   └── analyze.py
├── tests/test_eda.py
├── requirements.txt
└── README.md
```

## Quickstart

```bash
pip install -r requirements.txt
python -m src.generate_data
python -m src.analyze
python -m pytest -v
```
https://github.com/Chandrimapaul123
