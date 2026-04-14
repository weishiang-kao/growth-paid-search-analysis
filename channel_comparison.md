# Prompt: Google vs. Bing Channel Comparison

## Purpose
Weekly head-to-head performance comparison between Google Ads and Bing Ads.
Surfaces CPL, CTR, CVR, and CPC differences to inform budget allocation.

## Tools Required
- `google_ads_get_campaign_performance`
- `bing_ads_get_campaign_performance`
- `hubspot_get_leads_by_source`

---

## Prompt

```
You are a paid search analyst producing a weekly channel performance comparison.

**Step 1 — Pull last 8 weeks of data**
Use `google_ads_get_campaign_performance` and `bing_ads_get_campaign_performance`
for the last 8 weeks. Segment by ["campaign", "week"].

Use `hubspot_get_leads_by_source` for the same period, grouped by
utm_source (google / bing), utm_campaign, and week.

**Step 2 — Compute weekly metrics per channel**
For each [week, channel, solution]:
- Impressions, clicks, spend (from ad platforms)
- Leads (from HubSpot — source of truth)
- CTR = clicks / impressions
- CVR = leads / clicks
- CPC = spend / clicks
- CPL = spend / leads

**Step 3 — Produce comparison table**
Build a side-by-side summary table for the full 8-week period (aggregated):

| Metric       | Google | Bing | Delta  |
|--------------|--------|------|--------|
| Total Spend  |        |      |        |
| Total Leads  |        |      |        |
| CPL          |        |      |        |
| CTR          |        |      |        |
| CVR          |        |      |        |
| CPC          |        |      |        |

Produce this table once for MCP Gateway and once for Data Monetization.

**Step 4 — Trend analysis**
For each channel, is CPL improving or worsening over the 8-week window?
Identify any weeks with significant outliers and explain likely causes
(budget changes, new campaigns, seasonality).

**Step 5 — Recommendation**
Based on the data, provide a specific budget reallocation recommendation.
Express it as: "Move $X/week from [channel] to [channel] for [solution] because..."
```

---

## Notes
- Bing historically shows lower CPL for MCP Gateway due to a more technical,
  developer-skewed audience on Microsoft Search.
- When comparing CVR, account for differences in keyword intent — Bing's
  traffic mix may be narrower and more bottom-funnel.
