from pathlib import Path
import numpy as np
import pandas as pd


def generate_shopper_dataset(n_rows: int = 3600, seed: int = 103) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    ages = ["18-24", "25-34", "35-44", "45-54", "55+"]
    devices = ["Mobile", "Desktop", "Tablet"]
    sources = ["Organic Search", "Paid Social", "Email", "Paid Search", "Direct"]

    rows = []
    for i in range(n_rows):
        age = str(rng.choice(ages, p=[0.20, 0.36, 0.24, 0.13, 0.07]))
        gender = str(rng.choice(["Female", "Male", "Non-Binary"], p=[0.51, 0.46, 0.03]))
        dev = str(rng.choice(devices, p=[0.58, 0.33, 0.09]))
        src = str(rng.choice(sources, p=[0.28, 0.26, 0.16, 0.18, 0.12]))
        loyalty = bool(rng.random() < (0.52 if src == "Email" else 0.31))
        prev_orders = int(rng.poisson(4.2 if loyalty else 1.3))

        bounce_p = 0.26 + (0.08 if dev == "Mobile" else -0.07) + (0.07 if src == "Paid Social" else -0.05)
        bounced = bool(rng.random() < np.clip(bounce_p, 0.08, 0.55))

        if bounced:
            pages = 1
            views = int(rng.integers(0, 2))
            dwell = int(np.clip(rng.normal(24, 12), 5, 65))
            cart_adds = 0
            purchased = False
            coupon = False
        else:
            pages = int(np.clip(rng.poisson(5.8 + (2.0 if dev == "Desktop" else 0.0) + (1.2 if loyalty else 0.0)), 2, 24))
            views = int(np.clip(rng.poisson(3.2 + 0.4 * pages), 1, 20))
            dwell = int(np.clip(65 + 34 * pages + rng.normal(0, 48), 40, 1400))
            cart_p = 0.34 + 0.03 * views + (0.10 if dev == "Desktop" else -0.04) + (0.11 if loyalty else 0.0)
            cart_adds = int(rng.binomial(min(views, 6), np.clip(cart_p * 0.45, 0.05, 0.72)))
            if cart_adds > 0:
                coupon = bool(rng.random() < (0.48 if loyalty else 0.29))
                conv_p = (
                    0.35
                    + (0.14 if dev == "Desktop" else 0.0)
                    + (0.13 if loyalty else 0.0)
                    + (0.12 if coupon else 0.0)
                    + (0.08 if src == "Email" else 0.0)
                )
                purchased = bool(rng.random() < np.clip(conv_p, 0.10, 0.88))
            else:
                coupon = False
                purchased = False

        cart_abandoned = bool(cart_adds > 0 and not purchased)
        aov = round(float(np.clip(rng.normal(86 + (28 if loyalty else 0) + (14 if dev == "Desktop" else 0) + 6 * cart_adds, 29), 18, 420)), 2) if purchased else 0.0

        rows.append({
            "session_id": f"SES_{i+1:05d}",
            "customer_id": f"CUST_{rng.integers(1000, 3200)}",
            "age_group": age,
            "gender": gender,
            "device_type": dev,
            "traffic_source": src,
            "loyalty_member": loyalty,
            "previous_orders": prev_orders,
            "bounce_flag": bounced,
            "pages_per_session": pages,
            "product_views": views,
            "time_on_site_sec": dwell,
            "cart_additions": cart_adds,
            "coupon_used": coupon,
            "cart_abandoned": cart_abandoned,
            "purchased": purchased,
            "order_value_usd": aov,
        })

    return pd.DataFrame(rows)


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out = root / "data" / "ecommerce_shopper_behavior.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df = generate_shopper_dataset()
    df.to_csv(out, index=False)
    print(f"Generated {out} with shape {df.shape}")


if __name__ == "__main__":
    main()
