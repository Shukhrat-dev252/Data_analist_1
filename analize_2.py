import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from pathlib import Path

password = quote_plus("root")
engine = create_engine(f"mysql+pymysql://root:{password}@localhost:3306/olist")
sns.set_theme(style="whitegrid")
output_dir = Path(__file__).resolve().parent / "images"
output_dir.mkdir(parents=True, exist_ok=True)

rfm = pd.read_sql("SELECT * FROM rfm_segments", engine)

# ---------- 1. Выручка по месяцам + Чёрная пятница ----------
monthly = pd.read_sql("""
    SELECT DATE_FORMAT(o.order_purchase_timestamp, '%%Y-%%m') AS month,
           ROUND(SUM(oi.price), 2) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_purchase_timestamp >= '2017-01-01'
      AND o.order_purchase_timestamp <  '2018-09-01'
    GROUP BY month ORDER BY month
""", engine)

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(monthly["month"], monthly["revenue"] / 1000, marker="o")
ax.set_title("Выручка по месяцам (доставленные заказы), тыс.")
ax.set_ylabel("Выручка, тыс.")
ax.tick_params(axis="x", rotation=60)
peak = monthly.loc[monthly["month"] == "2017-11"].iloc[0]
ax.annotate("Чёрная пятница\n2017-11",
            xy=("2017-11", peak["revenue"] / 1000),
            xytext=("2017-06", 880),
            arrowprops=dict(arrowstyle="->", color="red", lw=1.5),
            color="red", fontsize=11)   
plt.tight_layout()
plt.savefig(output_dir / "monthly_revenue.png", dpi=150)
plt.show()

# ---------- 2. Сегменты RFM: доля клиентов и доля выручки ----------
seg = rfm.groupby("segment").agg(customers=("customer_unique_id", "count"),
                                 revenue=("monetary", "sum"))
seg["Клиенты, %"] = seg["customers"] / seg["customers"].sum() * 100
seg["Выручка, %"] = seg["revenue"] / seg["revenue"].sum() * 100
seg[["Клиенты, %", "Выручка, %"]].plot(kind="barh", figsize=(10, 5))
plt.title("Сегменты RFM: доля клиентов и доля выручки")
plt.xlabel("%")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig(output_dir / "rfm_segments.png", dpi=150)
plt.show()

# ---------- 3. Тепловая карта удержания по когортам ----------
orders = pd.read_sql("""
    SELECT c.customer_unique_id,
           DATE_FORMAT(o.order_purchase_timestamp, '%%Y-%%m-01') AS order_month
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
""", engine)

orders["order_month"] = pd.to_datetime(orders["order_month"]).dt.to_period("M")
orders["cohort"] = orders.groupby("customer_unique_id")["order_month"].transform("min")
orders["month_number"] = (orders["order_month"] - orders["cohort"]).apply(lambda x: x.n)
orders = orders.drop_duplicates(["customer_unique_id", "month_number"])

counts = orders.pivot_table(index="cohort", columns="month_number",
                            values="customer_unique_id", aggfunc="nunique")
retention = counts.divide(counts[0], axis=0) * 100
retention = retention.loc["2017-01":"2018-02", 1:6]
retention.index = retention.index.astype(str)

plt.figure(figsize=(10, 7))
sns.heatmap(retention, annot=True, fmt=".2f", cmap="Blues", cbar_kws={"label": "%"})
plt.title("Удержание клиентов по когортам, % вернувшихся")
plt.xlabel("Месяцев после первой покупки")
plt.ylabel("Когорта (месяц первой покупки)")
plt.tight_layout()
plt.savefig(output_dir / "cohort_retention.png", dpi=150)
plt.show()

# ---------- 4. Тест Манна-Уитни ----------
# Гипотеза: средний чек одного заказа у повторных клиентов отличается от одноразовых
rfm["aov"] = rfm["monetary"] / rfm["frequency"]
repeat = rfm.loc[rfm["frequency"] >= 2, "aov"]
once = rfm.loc[rfm["frequency"] == 1, "aov"]

u, p = stats.mannwhitneyu(repeat, once, alternative="two-sided")
cles = u / (len(repeat) * len(once))

print(f"Повторные клиенты: n={len(repeat)}, медиана чека = {repeat.median():.2f}")
print(f"Одноразовые клиенты: n={len(once)}, медиана чека = {once.median():.2f}")
print(f"U = {u:.0f}, p-value = {p:.4g}")
print(f"Вероятность, что чек случайного повторного клиента больше: {cles:.1%}")