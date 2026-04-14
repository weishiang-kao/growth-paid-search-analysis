# Prompt: Keyword Classification & Negative Strategy

## Purpose
Classify search terms by intent to identify negative keyword candidates
and surface match type optimization opportunities.

## Tools Required
- `google_ads_get_search_terms_report`
- `bing_ads_get_search_terms_report`

---

## Prompt

```
You are a paid search strategist reviewing search term reports to build
a negative keyword list and refine match type strategy.

**Step 1 — Pull search terms reports**
Use `google_ads_get_search_terms_report` and `bing_ads_get_search_terms_report`
for the last 30 days. Set min_impressions: 5 to filter noise.

**Step 2 — Classify each search term**
Assign each term one of these intent categories:

- **branded**: contains "vendia" or a Vendia product name
- **competitor**: references a known competitor
  (fastmcp, truefoundry, mintmcp, obot, supergateway)
- **generic**: high-intent product/category terms that match our ICP
  (e.g. "mcp gateway", "managed mcp server", "data monetization platform")
- **informational**: how/what/why queries — research intent, not buying
  (e.g. "what is mcp", "how to build mcp server", "mcp tutorial")
- **navigational**: looking for a specific site or resource
  (e.g. "vendia docs", "fastmcp github", "mcp server reddit")
- **unclassified**: everything else — flag for manual review

**Step 3 — Produce classification summary**
Return a table:

| Category      | Term Count | Impressions | Clicks | Spend  | Conversions | CVR  |
|---------------|------------|-------------|--------|--------|-------------|------|
| branded       |            |             |        |        |             |      |
| competitor    |            |             |        |        |             |      |
| generic       |            |             |        |        |             |      |
| informational |            |             |        |        |             |      |
| navigational  |            |             |        |        |             |      |
| unclassified  |            |             |        |        |             |      |

**Step 4 — Negative keyword candidates**
List all informational and navigational terms with 0 conversions and
>$10 spend. Format as a ready-to-upload negative keyword list:

[exact match negatives]
[what is mcp]
[how to build mcp server]
...

[phrase match negatives]
"tutorial"
"reddit"
...

**Step 5 — Match type observations**
Are any high-spend generic terms triggering irrelevant informational queries?
If so, recommend tightening to exact or phrase match for those terms.
```

---

## Notes
- Informational and navigational terms are the highest-priority negatives
  for bottom-funnel campaigns targeting developers (our ICP).
- Competitor terms warrant a separate branded/competitor campaign, not negatives.
- "Unclassified" terms with >$50 spend should be reviewed manually before
  adding as negatives — some may be valuable long-tail generic terms.
