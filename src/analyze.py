import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats


def run_analysis(project_root: Path | None = None) -> dict:
    root = Path(project_root) if project_root else Path(__file__).resolve().parent.parent
    out_dir = root / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(root / "data" / "ecommerce_shopper_behavior.csv")

    funnel = pd.DataFrame([
        {"stage": "1. All Sessions", "count": len(df)},
        {"stage": "2. Engaged (Non-Bounce)", "count": int((~df["bounce_flag"]).sum())},
        {"stage": "3. Product Viewers", "count": int((df["product_views"] > 0).sum())},
        {"stage": "4. Added to Cart", "count": int((df["cart_additions"] > 0).sum())},
        {"stage": "5. Completed Purchase", "count": int(df["purchased"].sum())},
    ])
    funnel["pct_of_sessions"] = (funnel["count"] / len(df) * 100).round(2)
    funnel.to_csv(out_dir / "conversion_funnel.csv", index=False)

    dev_src = (
        df.pivot_table(index="device_type", columns="traffic_source", values="purchased", aggfunc="mean") * 100
    ).round(2)
    dev_src.to_csv(out_dir / "device_channel_conversion.csv")

    loyalty_summary = (
        df.groupby("loyalty_member")
        .agg(
            sessions=("session_id", "count"),
            conversion_rate_pct=("purchased", lambda s: s.mean() * 100.0),
            avg_dwell_sec=("time_on_site_sec", "mean"),
            avg_buyer_aov_usd=("order_value_usd", lambda s: s[s > 0].mean()),
            cart_abandonment_rate_pct=("cart_abandoned", lambda s: s.sum() / max(1, (df.loc[s.index, "cart_additions"] > 0).sum()) * 100.0),
        )
        .round(2)
    )
    loyalty_summary.to_csv(out_dir / "loyalty_segment_summary.csv")

    dwell_buy = df.loc[df["purchased"], "time_on_site_sec"]
    dwell_non = df.loc[~df["purchased"], "time_on_site_sec"]
    _, dwell_p = stats.mannwhitneyu(dwell_buy, dwell_non, alternative="greater")
    _, dev_p, _, _ = stats.chi2_contingency(pd.crosstab(df["device_type"], df["purchased"]))

    sns.set_theme(style="whitegrid", context="notebook")

    # Chart 1: Conversion funnel & cart abandonment
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    sns.barplot(data=funnel, y="stage", x="count", hue="stage", palette="Blues_d", legend=False, ax=axes[0])
    for idx, row in funnel.iterrows():
        axes[0].text(row["count"] + 60, idx, f"{row['count']:,} ({row['pct_of_sessions']:.1f}%)", va="center", fontsize=9, fontweight="bold")
    axes[0].set_xlim(0, len(df) * 1.32)
    axes[0].set_title("Shopper Conversion Funnel Waterfall", fontweight="bold")
    axes[0].set_xlabel("Session Count")
    axes[0].set_ylabel("")

    cart_df = df[df["cart_additions"] > 0]
    ab_by_dev = (cart_df.groupby("device_type")["cart_abandoned"].mean() * 100).reset_index()
    sns.barplot(data=ab_by_dev, x="device_type", y="cart_abandoned", hue="device_type", palette="Oranges_r", legend=False, ax=axes[1])
    for idx, val in enumerate(ab_by_dev["cart_abandoned"]):
        axes[1].text(idx, val + 1.0, f"{val:.1f}%", ha="center", fontweight="bold")
    axes[1].set_ylim(0, ab_by_dev["cart_abandoned"].max() + 10)
    axes[1].set_title(f"Cart Abandonment Rate by Device (χ² p = {dev_p:.2e})", fontweight="bold")
    axes[1].set_xlabel("Device")
    axes[1].set_ylabel("Cart Abandonment (%)")
    plt.tight_layout()
    fig.savefig(out_dir / "shopper_conversion_funnel.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Chart 2: Device x Traffic source heatmap
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    sns.heatmap(dev_src, annot=True, fmt=".1f", cmap="YlGnBu", linewidths=0.6, ax=ax, cbar_kws={"label": "Conversion Rate (%)"})
    ax.set_title("Purchase Conversion Rate (%) by Device & Traffic Source", fontsize=13.5, fontweight="bold")
    ax.set_xlabel("Traffic Source")
    ax.set_ylabel("Device Type")
    plt.tight_layout()
    fig.savefig(out_dir / "shopper_device_channel_heatmap.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Chart 3: Dwell time distribution & loyalty AOV
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.0))
    plot_df = df.assign(outcome=df["purchased"].map({False: "Did Not Buy", True: "Purchased"}))
    sns.boxplot(data=plot_df, x="outcome", y="time_on_site_sec", hue="outcome", palette=["#94A3B8", "#0D9488"], legend=False, ax=axes[0])
    axes[0].set_title(f"Dwell Time: Buyers vs Non-Buyers (p = {dwell_p:.2e})", fontweight="bold")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Time on Site (seconds)")

    buyers = df[df["purchased"]].assign(member=df.loc[df["purchased"], "loyalty_member"].map({False: "Guest", True: "Loyalty Member"}))
    sns.violinplot(data=buyers, x="member", y="order_value_usd", hue="member", palette=["#64748B", "#2563EB"], legend=False, ax=axes[1])
    axes[1].set_title("Order Value Distribution: Guest vs. Loyalty", fontweight="bold")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Order Value (USD)")
    plt.tight_layout()
    fig.savefig(out_dir / "shopper_dwell_loyalty_aov.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    summary = {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_values": int(df.isna().sum().sum()),
        "overall_conversion_rate_pct": round(float(df["purchased"].mean() * 100), 2),
        "bounce_rate_pct": round(float(df["bounce_flag"].mean() * 100), 2),
        "cart_abandonment_overall_pct": round(float(df["cart_abandoned"].sum() / max(1, (df["cart_additions"] > 0).sum()) * 100), 2),
        "loyalty_conversion_pct": float(loyalty_summary.loc[True, "conversion_rate_pct"]),
        "guest_conversion_pct": float(loyalty_summary.loc[False, "conversion_rate_pct"]),
        "loyalty_aov_usd": float(loyalty_summary.loc[True, "avg_buyer_aov_usd"]),
        "guest_aov_usd": float(loyalty_summary.loc[False, "avg_buyer_aov_usd"]),
        "buyer_median_dwell_sec": round(float(dwell_buy.median()), 1),
        "non_buyer_median_dwell_sec": round(float(dwell_non.median()), 1),
        "dwell_mannwhitney_p": float(dwell_p),
        "device_chi2_p": float(dev_p),
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(run_analysis(), indent=2))
