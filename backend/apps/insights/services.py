from collections import Counter
from datetime import timedelta
from django.db.models import Count, Q
from django.utils import timezone
from apps.tickets.models import Ticket


def build_business_insights(business_id, days=30):
    """Build explainable operational insights from one tenant's ticket records."""
    days = max(7, min(int(days), 90))
    now = timezone.now()
    start = now - timedelta(days=days)
    tickets = Ticket.objects.filter(business_id=business_id)
    recent = tickets.filter(created_at__gte=start)
    total = tickets.count()
    recent_total = recent.count()
    resolved = tickets.filter(status=Ticket.Status.RESOLVED).count()
    open_count = tickets.exclude(status=Ticket.Status.RESOLVED).count()
    overdue = tickets.filter(sla_due_at__lt=now).exclude(status=Ticket.Status.RESOLVED).count()
    resolution_rate = round((resolved / total) * 100, 1) if total else 0

    def distribution(field):
        return list(recent.values(field).annotate(count=Count("id")).order_by("-count", field))

    categories = distribution("category")
    sentiments = distribution("sentiment")
    priorities = distribution("priority")
    statuses = distribution("status")
    daily = []
    for offset in range(days - 1, -1, -1):
        day = (now - timedelta(days=offset)).date()
        day_qs = recent.filter(created_at__date=day)
        daily.append({"date": day.isoformat(), "created": day_qs.count(),
                      "resolved": recent.filter(resolved_at__date=day).count()})

    recommendations = []
    if overdue:
        recommendations.append({"severity": "high", "title": "Review overdue tickets",
            "detail": f"{overdue} unresolved ticket(s) are past their SLA deadline. Prioritise the oldest and highest-priority cases."})
    if recent_total:
        top_category = categories[0] if categories else None
        if top_category and top_category["count"] >= 3:
            recommendations.append({"severity": "medium", "title": f"Investigate {top_category['category']} complaints",
                "detail": f"{top_category['count']} tickets in the selected period were tagged {top_category['category']}. Review the underlying causes before changing operations."})
        negative = sum(row["count"] for row in sentiments if str(row["sentiment"]).lower() in {"negative", "very negative"})
        negative_rate = round(negative / recent_total * 100, 1)
        if negative_rate >= 30:
            recommendations.append({"severity": "high", "title": "Address negative customer sentiment",
                "detail": f"{negative_rate}% of recent tickets have negative sentiment. Review recurring themes and follow up with affected customers."})
        high_priority = sum(row["count"] for row in priorities if row["priority"] in {"High", "Critical"})
        if high_priority >= 3:
            recommendations.append({"severity": "medium", "title": "Check high-priority workload",
                "detail": f"{high_priority} recent tickets are marked High or Critical. Confirm staffing and assignment coverage."})
    if not recommendations:
        recommendations.append({"severity": "info", "title": "Keep monitoring support trends",
            "detail": "There is not enough ticket activity to identify a strong recurring issue yet. Continue recording and categorising customer complaints."})

    top_issues = []
    for row in categories[:5]:
        top_issues.append({"category": row["category"] or "Uncategorised", "count": row["count"],
            "share": round(row["count"] / recent_total * 100, 1) if recent_total else 0})

    return {"period_days": days, "generated_at": now.isoformat(),
        "summary": {"all_time_tickets": total, "period_tickets": recent_total,
            "resolved_tickets": resolved, "unresolved_tickets": open_count,
            "overdue_tickets": overdue, "resolution_rate": resolution_rate},
        "distributions": {"categories": categories, "sentiments": sentiments,
            "priorities": priorities, "statuses": statuses},
        "daily_trend": daily, "top_issues": top_issues, "recommendations": recommendations}
