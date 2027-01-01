# Phase 7 — Business Weakness Intelligence

## Purpose
Provide business owners and support teams with explainable operational insights derived from the ticket records already stored by ResolveX AI. This phase does not claim to discover proven root causes; it surfaces measurable patterns for human review.

## Backend
- New Django app: `apps.insights`.
- Endpoint: `GET /api/businesses/{business_id}/insights/?days=30`.
- Requires authentication and active membership in the requested business.
- Supported periods: 7, 30, 60, or 90 days (the API accepts any integer in the 7–90 range).
- Calculates all-time totals, period ticket count, resolution rate, unresolved and overdue totals, category/sentiment/priority/status distributions, daily created/resolved activity, top complaint themes, and rule-based recommendations.
- All ticket queries are filtered by the URL business ID. No cross-tenant aggregation is performed.

## Recommendation rules
- Flag unresolved tickets past SLA as high severity.
- Surface a category when it has at least three tickets in the selected period.
- Flag negative sentiment when it represents at least 30% of tickets (sentiment labels `Negative` and `Very Negative`).
- Surface high-priority workload when at least three tickets are High or Critical.
- When there is insufficient evidence, return a monitoring recommendation rather than inventing a weakness.

## Frontend
- Replaces the Business insights placeholder with a live React dashboard.
- Includes period selection, KPI cards, daily ticket activity, top complaint themes, sentiment/priority/status distributions, and recommended actions.
- Displays loading and API error states.

## API response
The response includes `period_days`, `generated_at`, `summary`, `distributions`, `daily_trend`, `top_issues`, and `recommendations`.

## Limitations
- Recommendations are deterministic heuristics, not causal analysis or a trained predictive model.
- Sentiment insights depend on ticket AI classification quality and the labels stored in the database.
- The daily trend is ticket activity, not a measure of customer satisfaction.
- Exporting reports, forecasting, department-level comparisons, and scheduled notifications are not included in this phase.
