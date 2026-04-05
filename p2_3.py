import pandas as pd
from scipy.stats import shapiro, kstest, levene, kruskal, chi2_contingency

try:
    import scikit_posthocs as sp
except ImportError:
    sp = None
def p2_3():
    df = pd.read_excel("malaria2.xlsx", sheet_name="otchet", engine="openpyxl")
    df.columns = df.columns.str.strip()

    norm_death_col = None
    for col in df.columns:
        if col.lower().replace(" ", "") in ["normdeath", "norm.death", "norm_death"]:
            norm_death_col = col
            break

    if norm_death_col is None:
        raise ValueError(f"Не найден столбец NormDeath. Доступные столбцы: {df.columns.tolist()}")

    df = df[["Location", norm_death_col, "Sub-Region"]].copy()
    df.columns = ["country", "norm_death", "subregion"]

    df["norm_death"] = (
        df["norm_death"]
        .astype(str)
        .str.replace(" ", "", regex=False)
        .str.replace(",", ".", regex=False)
    )
    df["norm_death"] = pd.to_numeric(df["norm_death"], errors="coerce")
    df = df.dropna(subset=["norm_death", "subregion"])

    order = [
        "Northern Africa",
        "Western Africa",
        "Eastern Africa",
        "Middle Africa",
        "Southern Africa",
    ]

    df = df[df["subregion"].isin(order)].copy()

    groups = [df[df["subregion"] == region]["norm_death"] for region in order]
    values = df["norm_death"]

    print("Данные:")
    print(df.head())
    print()

    print("1. Шапиро–Уилка")
    print(shapiro(values))
    print()

    print("2. Колмогоров–Смирнов")
    z = (values - values.mean()) / values.std(ddof=1)
    print(kstest(z, "norm"))
    print()

    print("3. Левен")
    print(levene(*groups))
    print()

    print("4. Краскел–Уоллис")
    print(kruskal(*groups))
    print()

    print("5. Данн")
    if sp is None:
        print("Нужно установить scikit-posthocs:")
        print("pip install scikit-posthocs")
    else:
        dunn = sp.posthoc_dunn(df, val_col="norm_death", group_col="subregion", p_adjust="bonferroni")
        dunn = dunn.reindex(index=order, columns=order)
        print(dunn)
    print()

    print("6. Хи-квадрат Пирсона")
    df["death_group"] = pd.qcut(df["norm_death"], q=3, labels=["Low", "Medium", "High"], duplicates="drop")
    table = pd.crosstab(df["subregion"], df["death_group"]).reindex(order)
    print(table)
    print()
    print(chi2_contingency(table))