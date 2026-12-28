from collections import Counter

def summarise(rows: list[dict], app_opens: int) -> dict:
    total = len(rows)
    n = total or 1
    lifts = [r["clarity_after"] - r["clarity_before"] for r in rows if r.get("clarity_after")]
    return {
        "total": total,
        "app_opens": app_opens,
        "schools": Counter(r["school_name"].title() for r in rows),
        "stream_pct": {k: round(100 * v / n, 1) for k, v in Counter(r["top_stream"] for r in rows).items()},
        "whatsapp_rate": sum(r["whatsapp_shared"] for r in rows) / n,
        "pdf_rate": sum(r["pdf_downloaded"] for r in rows) / n,
        "avg_clarity_lift": sum(lifts) / len(lifts) if lifts else None,
        "clarity_responses": len(lifts),
    }
