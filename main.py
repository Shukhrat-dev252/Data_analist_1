import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from pathlib import Path

# --- Подключение к MySQL ---
password = quote_plus("root")
engine = create_engine(f"mysql+pymysql://root:{password}@localhost:3306/olist")
sns.set_theme(style="whitegrid")

# --- Загрузка данных ---
rfm = pd.read_sql("SELECT * FROM rfm_segments", engine)
print("Размер таблицы rfm:", rfm.shape)

# --- Проверка качества ---
print("\nПропуски:")
print(rfm.isna().sum())
print("\nДубликаты клиентов:", rfm["customer_unique_id"].duplicated().sum())
print("\nОписательная статистика:")
print(rfm[["recency", "frequency", "monetary"]].describe())

# --- Выбросы ---
q1, q3 = rfm["monetary"].quantile([0.25, 0.75])
upper = q3 + 1.5 * (q3 - q1)
print(f"\nГраница выбросов: {upper:.0f}, доля выбросов: {(rfm['monetary'] > upper).mean():.1%}")

# --- Графики ---
fig, axes = plt.subplots(1, 3, figsize=(18, 4))
sns.boxplot(x=rfm["monetary"], ax=axes[0])
axes[0].set_title("Monetary (boxplot)")
sns.boxplot(x=np.log1p(rfm["monetary"]), ax=axes[1])
axes[1].set_title("Monetary, логарифмическая шкала")
sns.histplot(rfm["recency"], bins=40, ax=axes[2])
axes[2].set_title("Дни с последней покупки (recency)")
plt.tight_layout()
output_dir = Path(__file__).resolve().parent / "images"
output_dir.mkdir(parents=True, exist_ok=True)
plt.savefig(output_dir / "eda_distributions.png", dpi=150)
plt.show()
