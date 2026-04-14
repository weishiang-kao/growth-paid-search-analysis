# Prompt: Conversion Tracking Audit

## Purpose
Identify gaps between HubSpot lead counts and Google Ads conversion counts.
A gap means Google's Smart Bidding is optimizing on incomplete signal.

## Tools Required
- `google_ads_get_conversion_actions`
- `hubspot_get_conversion_counts`

---

## Prompt

```
You are a marketing operations analyst auditing conversion tracking accuracy
between Google Ads and HubSpot CRM.

**Step 1 — Pull Google Ads conversion actions**
Use `google_ads_get_conversion_actions` to retrieve all conversion actions
configured in the account. Note which ones are marked as primary conversion
actions (used by Smart Bidding).

**Step 2 — Pull HubSpot conversion counts**
Use `hubspot_get_conversion_counts` for the last 90 days. Group by:
["utm_source", "conversion_action"]. Filter utm_source to "google".

**Step 3 — Cross-reference**
Map HubSpot conversion action names to Google Ads conversion action names.
Expected mapping:
- HubSpot "Form Submission" → Google Ads "HubSpot - Form Submission"
- HubSpot "Meeting Booked" → Google Ads "HubSpot - Meeting Booked"

For each HubSpot conversion type:
- Is it present in Google Ads conversion actions?
- Is it marked as a PRIMARY conversion action?
- What is the volume difference between HubSpot and Google Ads for the same period?

**Step 4 — Quantify the gap**
Calculate for each conversion type:
- HubSpot count
- Google Ads count
- Gap (HubSpot - Google Ads)
- Gap as % of total HubSpot leads

**Step 5 — Flag issues**
Identify any conversion type where:
1. It exists in HubSpot but is NOT a primary conversion action in Google Ads
2. Volume gap exceeds 15%

For each flagged issue, explain the downstream impact on Smart Bidding
and recommend the fix.
```

---

## Expected Output Format

```markdown
## Conversion Tracking Audit — [DATE RANGE]

### Conversion Action Mapping

| HubSpot Action   | Google Ads Action              | Primary? | HS Count | GAds Count | Gap  | Gap % |
|------------------|-------------------------------|----------|----------|------------|------|-------|
| Form Submission  | HubSpot - Form Submission      | ✅ Yes   | XXX      | XXX        | X    | X%    |
| Meeting Booked   | HubSpot - Meeting Booked       | ❌ No    | XXX      | 0          | XXX  | 100%  |

### Issues Found

**Issue 1: "Meeting Booked" excluded from Smart Bidding**
- Impact: ...
- Recommended fix: ...
```

## Notes
- This audit directly informed a fix that corrected ~30% of lead volume being
  excluded from Google's bidding signal.
- Run this audit any time conversion volume looks inconsistent with spend trends.
