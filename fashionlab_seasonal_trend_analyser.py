"""Seasonal Trend Analyser — track fashion trend momentum across seasons.

Given search-interest style scores per season, computes growth rates,
classifies trends as rising / peaking / fading / evergreen, forecasts
next season with a damped trend, and ranks investment-worthy trends.
"""
import statistics

# Trend -> interest score (0-100) for the last 6 seasons
TREND_DATA = {
    "Oversized blazers": [42, 48, 55, 61, 66, 70],
    "Cargo trousers": [30, 45, 62, 74, 71, 63],
    "Ballet flats": [18, 25, 38, 52, 64, 78],
    "Neon colours": [55, 60, 48, 35, 26, 20],
    "Denim-on-denim": [35, 38, 36, 40, 39, 41],
    "Metallic fabrics": [12, 16, 24, 39, 55, 72],
    "Pleated midi skirts": [48, 50, 49, 51, 50, 52],
    "Chunky loafers": [40, 52, 63, 68, 66, 60],
    "Sheer layering": [10, 14, 22, 34, 47, 58],
    "Quiet luxury neutrals": [38, 45, 54, 63, 70, 75],
}

SEASONS = ["SS24", "AW24", "SS25", "AW25", "SS26", "AW26"]


def growth_rate(series: list[int]) -> float:
    """Average per-season percentage growth."""
    rates = [(b - a) / a * 100 for a, b in zip(series, series[1:]) if a]
    return round(statistics.mean(rates), 1)


def classify(series: list[int]) -> str:
    recent = series[-1] - series[-3]
    volatility = statistics.pstdev(series)
    if series[-1] >= 70 and recent > 5:
        return "rising star"
    if recent < -8:
        return "fading"
    if series[-1] >= 60 and recent <= 5:
        return "peaking"
    if volatility < 6:
        return "evergreen"
    return "emerging" if recent > 0 else "cooling"


def forecast_next(series: list[int], damping: float = 0.6) -> float:
    """Damped linear-trend forecast for the next season, clamped 0-100."""
    n = len(series)
    xs = list(range(n))
    slope = ((n * sum(x * y for x, y in zip(xs, series)) - sum(xs) * sum(series))
             / (n * sum(x * x for x in xs) - sum(xs) ** 2))
    return round(max(0.0, min(100.0, series[-1] + slope * damping)), 1)


def analyse(data: dict[str, list[int]]) -> list[dict]:
    rows = []
    for trend, series in data.items():
        rows.append({"trend": trend, "latest": series[-1],
                     "growth_pct": growth_rate(series),
                     "status": classify(series),
                     "forecast": forecast_next(series),
                     "peak": max(series)})
    return sorted(rows, key=lambda r: r["forecast"], reverse=True)


if __name__ == "__main__":
    print("=== Seasonal Trend Analyser ===")
    print(f"Seasons tracked: {', '.join(SEASONS)}\n")
    rows = analyse(TREND_DATA)
    print(f"{'Trend':24s} {'Now':>4s} {'Growth':>8s} {'Next':>6s}  Status")
    for r in rows:
        print(f"{r['trend']:24s} {r['latest']:>4d} {r['growth_pct']:>+7.1f}% "
              f"{r['forecast']:>6.1f}  {r['status']}")
    print("\nTop 3 to invest in next season:")
    for r in rows[:3]:
        print(f"  - {r['trend']} (forecast {r['forecast']}, {r['status']})")
    fading = [r["trend"] for r in rows if r["status"] == "fading"]
    print("\nTrends to stop buying:", ", ".join(fading) or "none")
    evergreen = [r["trend"] for r in rows if r["status"] == "evergreen"]
    print("Evergreen staples:", ", ".join(evergreen) or "none")
