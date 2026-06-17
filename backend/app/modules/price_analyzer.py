def analyze_prices(responses: list) -> dict:
    """Analyze and compare supplier responses."""
    if not responses:
        return {}

    totals = [r["total"] for r in responses]
    min_price = min(totals)
    max_price = max(totals)
    avg_price = sum(totals) / len(totals)

    comparison = []
    for r in responses:
        diff = r["total"] - min_price
        diff_pct = (diff / min_price * 100) if min_price > 0 else 0

        # Combined score: price 70%, delivery 15%, warranty 15%
        price_score = (min_price / r["total"] * 100) if r["total"] > 0 else 0
        delivery_score = min(100, (30 / max(r["delivery_days"], 1)) * 100)
        warranty_score = min(100, (r["warranty_years"] / 3) * 100)
        combined = price_score * 0.7 + delivery_score * 0.15 + warranty_score * 0.15

        comparison.append({
            **r,
            "price_difference": diff,
            "price_difference_percent": round(diff_pct, 2),
            "combined_score": round(combined, 1),
        })

    comparison.sort(key=lambda x: x["total"])
    for i, item in enumerate(comparison):
        item["rank"] = i + 1

    best = comparison[0]

    return {
        "comparison": comparison,
        "best_supplier_id": best["supplier_id"],
        "best_supplier_name": best["supplier_name"],
        "min_price": min_price,
        "max_price": max_price,
        "avg_price": round(avg_price, 2),
        "savings_absolute": round(max_price - min_price, 2),
        "savings_percent": round((max_price - min_price) / max_price * 100, 2) if max_price > 0 else 0,
        "suppliers_count": len(responses),
    }
