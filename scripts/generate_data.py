from pathlib import Path
import numpy as np
import pandas as pd


# Generate the synthetic raw CSV files used by the analysis.
# A fixed seed keeps the same data each time the script runs.
SEED = 20260815
rng = np.random.default_rng(SEED)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

N_USERS = 3000
START_DATE = pd.Timestamp("2026-01-01")
END_DATE = pd.Timestamp("2026-06-30")


def random_datetime(start, end, size):
    seconds = int((end - start).total_seconds())
    offsets = rng.integers(0, seconds + 1, size=size)
    return start + pd.to_timedelta(offsets, unit="s")


# -------------------------
# users.csv
# -------------------------
user_ids = np.arange(100001, 100001 + N_USERS)
signup_dates = random_datetime(START_DATE, END_DATE, N_USERS)

countries = rng.choice(
    ["United States", "Canada", "United Kingdom", "Australia"],
    size=N_USERS,
    p=[0.60, 0.15, 0.15, 0.10],
)

devices = rng.choice(["mobile", "desktop", "tablet"], size=N_USERS, p=[0.58, 0.34, 0.08])
channels = rng.choice(
    ["organic_search", "paid_search", "paid_social", "email", "referral", "direct"],
    size=N_USERS,
    p=[0.30, 0.20, 0.20, 0.15, 0.10, 0.05],
)

users = pd.DataFrame({
    "user_id": user_ids,
    "signup_date": signup_dates,
    "country": countries,
    "device": devices,
    "acquisition_channel": channels,
})

# Add a few inconsistent values for the cleaning step.
users.loc[rng.choice(users.index, 22, replace=False), "country"] = np.nan
users.loc[rng.choice(users.index, 20, replace=False), "device"] = "Mobile"
users.loc[rng.choice(users.index, 18, replace=False), "device"] = "desktop "
users.loc[rng.choice(users.index, 18, replace=False), "acquisition_channel"] = "Paid Social"
users.loc[rng.choice(users.index, 16, replace=False), "acquisition_channel"] = "organic-search"
users = pd.concat([users, users.sample(12, random_state=SEED)], ignore_index=True)
users.to_csv(DATA / "users.csv", index=False)


# -------------------------
# events.csv and orders.csv
# -------------------------
event_rows = []
order_rows = []
event_id = 1
order_id = 500001

category_prices = {
    "Electronics": (80, 320),
    "Home": (25, 140),
    "Fitness": (20, 120),
    "Beauty": (10, 70),
    "Accessories": (8, 55),
}
categories = list(category_prices)
category_probs = [0.22, 0.24, 0.18, 0.16, 0.20]

for row in users.iloc[:N_USERS].itertuples(index=False):
    signup = pd.Timestamp(row.signup_date)
    device = str(row.device).strip().lower()
    if device == "mobile":
        cart_prob = 0.70
        checkout_prob = 0.60
    elif device == "desktop":
        cart_prob = 0.66
        checkout_prob = 0.79
    else:
        cart_prob = 0.64
        checkout_prob = 0.72

    channel = str(row.acquisition_channel).strip().lower().replace(" ", "_").replace("-", "_")
    if channel == "paid_social":
        cart_prob -= 0.05

    session_id = f"S{row.user_id}_1"
    base_time = signup + pd.Timedelta(hours=int(rng.integers(1, 72)))

    event_rows.append([event_id, row.user_id, base_time, "view_product", session_id])
    event_id += 1

    reached_cart = rng.random() < cart_prob
    reached_checkout = False
    purchased = False

    if reached_cart:
        cart_time = base_time + pd.Timedelta(minutes=int(rng.integers(2, 18)))
        event_rows.append([event_id, row.user_id, cart_time, "add_to_cart", session_id])
        event_id += 1

        reached_checkout = rng.random() < checkout_prob
        if reached_checkout:
            checkout_time = cart_time + pd.Timedelta(minutes=int(rng.integers(1, 12)))
            event_rows.append([event_id, row.user_id, checkout_time, "checkout", session_id])
            event_id += 1

            purchased = rng.random() < 0.80
            if purchased:
                purchase_time = checkout_time + pd.Timedelta(minutes=int(rng.integers(1, 10)))
                event_rows.append([event_id, row.user_id, purchase_time, "purchase", session_id])
                event_id += 1

                category = rng.choice(categories, p=category_probs)
                low, high = category_prices[category]
                quantity = int(rng.choice([1, 1, 1, 2, 2, 3]))
                price = round(float(rng.uniform(low, high)), 2)
                revenue = round(quantity * price, 2)
                order_rows.append([order_id, row.user_id, purchase_time, category, quantity, price, revenue])
                order_id += 1

    # Some purchasing customers return for another order later.
    if purchased and rng.random() < 0.22:
        repeat_time = base_time + pd.Timedelta(days=int(rng.integers(14, 75)), hours=int(rng.integers(0, 12)))
        if repeat_time <= pd.Timestamp("2026-07-31"):
            repeat_session = f"S{row.user_id}_2"
            event_rows.append([event_id, row.user_id, repeat_time, "view_product", repeat_session])
            event_id += 1
            event_rows.append([event_id, row.user_id, repeat_time + pd.Timedelta(minutes=4), "add_to_cart", repeat_session])
            event_id += 1
            event_rows.append([event_id, row.user_id, repeat_time + pd.Timedelta(minutes=8), "checkout", repeat_session])
            event_id += 1
            event_rows.append([event_id, row.user_id, repeat_time + pd.Timedelta(minutes=12), "purchase", repeat_session])
            event_id += 1

            category = rng.choice(categories, p=category_probs)
            low, high = category_prices[category]
            quantity = int(rng.choice([1, 1, 1, 2, 2, 3]))
            price = round(float(rng.uniform(low, high)), 2)
            revenue = round(quantity * price, 2)
            order_rows.append([order_id, row.user_id, repeat_time + pd.Timedelta(minutes=12), category, quantity, price, revenue])
            order_id += 1


events = pd.DataFrame(event_rows, columns=["event_id", "user_id", "event_time", "event_type", "session_id"])
orders = pd.DataFrame(order_rows, columns=["order_id", "user_id", "order_date", "product_category", "quantity", "price", "revenue"])

# Add a few event issues for the cleaning step.
events.loc[rng.choice(events.index, 16, replace=False), "event_type"] = "View Product"
events.loc[rng.choice(events.index, 14, replace=False), "event_type"] = "add-to-cart"
events.loc[rng.choice(events.index, 10, replace=False), "session_id"] = np.nan
bad_event_idx = rng.choice(events.index, 6, replace=False)
events.loc[bad_event_idx, "event_type"] = "unknown_event"
events = pd.concat([events, events.sample(18, random_state=SEED + 1)], ignore_index=True)

# Add a few order issues for the cleaning step.
if len(orders) > 100:
    orders.loc[rng.choice(orders.index, 6, replace=False), "quantity"] = 0
    orders.loc[rng.choice(orders.index, 5, replace=False), "price"] = -10
    mismatch_idx = rng.choice(orders.index, 8, replace=False)
    orders.loc[mismatch_idx, "revenue"] = orders.loc[mismatch_idx, "revenue"] * 3
orders = pd.concat([orders, orders.sample(10, random_state=SEED + 2)], ignore_index=True)

events.to_csv(DATA / "events.csv", index=False)
orders.to_csv(DATA / "orders.csv", index=False)


# -------------------------
# experiments.csv
# -------------------------
experiment_users = rng.choice(user_ids, size=1800, replace=False)
rng.shuffle(experiment_users)
control_users = experiment_users[:900]
treatment_users = experiment_users[900:]

experiment_rows = []
for group, ids, conversion_prob in [
    ("control", control_users, 0.46),
    ("treatment", treatment_users, 0.52),
]:
    for uid in ids:
        exposure_date = START_DATE + pd.Timedelta(days=int(rng.integers(150, 176)))
        converted = int(rng.random() < conversion_prob)
        experiment_rows.append([uid, group, exposure_date, converted])

experiments = pd.DataFrame(
    experiment_rows,
    columns=["user_id", "experiment_group", "exposure_date", "converted"],
)

# Add a few label and duplicate issues for the cleaning step.
experiments.loc[rng.choice(experiments.index, 8, replace=False), "experiment_group"] = "Treatment"
experiments.loc[rng.choice(experiments.index, 6, replace=False), "experiment_group"] = "control "
experiments = pd.concat([experiments, experiments.sample(6, random_state=SEED + 3)], ignore_index=True)
experiments.to_csv(DATA / "experiments.csv", index=False)

print("Synthetic data created:")
print(f"users.csv: {len(users):,} rows")
print(f"events.csv: {len(events):,} rows")
print(f"orders.csv: {len(orders):,} rows")
print(f"experiments.csv: {len(experiments):,} rows")
