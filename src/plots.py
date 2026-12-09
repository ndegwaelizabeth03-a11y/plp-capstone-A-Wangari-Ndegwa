"""Charts used in the EDA notebook."""
import numpy as np
import matplotlib.pyplot as plt

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def univariate(orders, buys):
    fig, ax = plt.subplots(1, 2, figsize=(12, 4))
    ax[0].hist(np.log10(orders.value), bins=40); ax[0].set(title="Order value (log10 GBP)", ylabel="Orders")
    ax[1].hist(np.log10(buys.price), bins=40); ax[1].set(title="Unit price (log10 GBP)", ylabel="Lines")
    plt.show()


def bivariate(orders, buys):
    fig, ax = plt.subplots(1, 2, figsize=(12, 4))
    ax[0].scatter(orders.lines, orders.value, s=5, alpha=.3)
    ax[0].set(xscale="log", yscale="log", xlabel="Lines per order", ylabel="Order value (GBP)",
              title="Basket size against value")
    w = buys.groupby(buys.invoicedate.dt.dayofweek).revenue.sum()
    ax[1].bar([DAYS[i] for i in w.index], w.values); ax[1].set(title="Sales by weekday (GBP)")
    plt.show()


def weekly(series):
    ax = series.plot(figsize=(12, 4), alpha=.4, label="Weekly")
    series.rolling(4).mean().plot(ax=ax, label="4-week average")
    ax.set(title="Weekly net revenue (GBP)", xlabel=""); ax.legend(); plt.show()


def segments(seg):
    seg.revenue_share_pct.iloc[::-1].plot.barh(title="Share of identified-customer revenue (%)")
    plt.show()


def heatmap(retention):
    plt.figure(figsize=(14, 8)); plt.imshow(retention, aspect="auto", cmap="Blues", vmin=0, vmax=60)
    plt.colorbar(label="% active (colour capped at 60)")
    plt.yticks(range(len(retention)), retention.index.astype(str))
    plt.xlabel("Months since first purchase"); plt.title("Cohort retention"); plt.show()
