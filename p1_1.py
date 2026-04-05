import pandas as pd
from scipy.stats import shapiro, kstest, levene, kruskal, chi2_contingency

try:
    import scikit_posthocs as sp
except ImportError:
    sp = None

def p1_1():
    df = pd.read_excel("malaria2.xlsx", sheet_name="otchet", engine="openpyxl")

    df = df[["Location", "Number of cases", "Population", "Norm", "Sub-Region"]].copy()
    df.columns = ["country", "cases", "population", "norm_cases", "subregion"]

    df["cases"] = (
        df["cases"]
        .astype(str)
        .str.replace(" ", "", regex=False)
        .str.replace(",", ".", regex=False)
    )
    df["cases"] = pd.to_numeric(df["cases"], errors="coerce")
    df["population"] = pd.to_numeric(df["population"], errors="coerce")
    df["norm_cases"] = pd.to_numeric(df["norm_cases"], errors="coerce")

    df = df.dropna(subset=["cases", "population", "norm_cases", "subregion"])

    order = [
        "Northern Africa",
        "Western Africa",
        "Eastern Africa",
        "Middle Africa",
        "Southern Africa",
    ]

    df = df[df["subregion"].isin(order)].copy()

    groups = [df[df["subregion"] == region]["norm_cases"] for region in order]

    print("Данные:")
    print(df.head())
    print()

    print("1. Шапиро–Уилка")
    print(shapiro(df["norm_cases"]))
    print()

    print("2. Колмогоров–Смирнов")
    z = (df["norm_cases"] - df["norm_cases"].mean()) / df["norm_cases"].std(ddof=1)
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
        dunn = sp.posthoc_dunn(df, val_col="norm_cases", group_col="subregion", p_adjust="bonferroni")
        dunn = dunn.reindex(index=order, columns=order)
        print(dunn)
    print()

    print("6. Хи-квадрат Пирсона")
    df["cases_group"] = pd.qcut(df["norm_cases"], q=3, labels=["Low", "Medium", "High"], duplicates="drop")
    table = pd.crosstab(df["subregion"], df["cases_group"]).reindex(order)
    print(table)
    print()
    print(chi2_contingency(table))