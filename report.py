import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

df = pd.read_csv("Superstore.csv", encoding="latin1")
df["Year"] = pd.to_datetime(df["Order Date"]).dt.year
BLUE, RED, GREY = "#2f6690", "#c0392b", "#b0b0b0"

def page(title, takeaway):
    fig, ax = plt.subplots(figsize=(11, 6.5))
    fig.suptitle(title, fontsize=17, fontweight="bold")
    fig.text(0.5, 0.03, takeaway, ha="center", fontsize=11)
    fig.subplots_adjust(left=0.15, right=0.95, bottom=0.15, top=0.87)
    ax.spines[["top", "right"]].set_visible(False)
    return fig, ax

def save(pdf, fig):
    pdf.savefig(fig)
    plt.close(fig)

with PdfPages("Superstore_Report.pdf") as pdf:
    fig, ax = page("Superstore Sales Story, 2014-2017", "")
    ax.axis("off")
    ax.text(0, 0.95, f"Total sales: ${df.Sales.sum():,.0f}\n"
        f"Total profit: ${df.Profit.sum():,.0f}\n"
        f"Profit margin: {df.Profit.sum()/df.Sales.sum():.1%}\n\n"
        "Key takeaways\n"
        "1. Sales grew about 51% from 2014 to 2017.\n"
        "2. Tables, Bookcases and Supplies lose money.\n"
        "3. Orders with 30% or higher discount lose money overall.\n"
        "4. Central region has the weakest profit margin.\n\n"
        "Suggested actions\n"
        "- Review discounts above 20%.\n"
        "- Check pricing and costs of Tables and Bookcases.\n"
        "- Study discounting in the Central region.", fontsize=14, va="top")
    save(pdf, fig)

    y = df.groupby("Year")[["Sales", "Profit"]].sum() / 1000
    fig, ax = page("Sales and profit by year", "Sales dipped slightly in 2015, then grew strongly. Profit rose every year.")
    y.plot(kind="bar", ax=ax, color=[GREY, BLUE], rot=0)
    for c in ax.containers:
        ax.bar_label(c, fmt="$%.0fK")
    ax.set_ylabel("USD (thousands)")
    save(pdf, fig)

    s = df.groupby("Sub-Category").Profit.sum().sort_values() / 1000
    fig, ax = page("Profit by sub-category", "Red bars are loss-making. Copiers earn the most; Tables lose the most.")
    bars = ax.barh(s.index, s, color=[RED if v < 0 else BLUE for v in s])
    ax.bar_label(bars, fmt="$%.1fK", padding=3, fontsize=9)
    ax.set_xlabel("Profit, USD (thousands)")
    ax.margins(x=0.12)
    save(pdf, fig)

    r = df.groupby("Region")[["Sales", "Profit"]].sum()
    m = (r.Profit / r.Sales * 100).sort_values()
    fig, ax = page("Profit margin by region", "Central keeps the least profit from each dollar of sales; West keeps the most.")
    bars = ax.barh(m.index, m, color=[RED if i == "Central" else BLUE for i in m.index])
    ax.bar_label(bars, fmt="%.1f%%", padding=3)
    ax.set_xlabel("Profit margin (%)")
    save(pdf, fig)

    band = pd.cut(df.Discount, [-1, 0, 0.2, 1], labels=["No discount", "Up to 20%", "30% or more"])
    d = df.groupby(band, observed=False).Profit.sum() / 1000
    fig, ax = page("Profit by discount level", "High discounts are linked with losses. This data alone does not prove they are the only cause.")
    bars = ax.bar(d.index.astype(str), d, color=[RED if v < 0 else BLUE for v in d])
    ax.bar_label(bars, fmt="$%.0fK")
    ax.axhline(0, color="black", lw=0.8)
    ax.set_ylabel("Profit, USD (thousands)")
    save(pdf, fig)
print("done")
