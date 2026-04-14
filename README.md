# Paid Search Analysis — Claude + MCP Gateway Workflow

## Context

Vendia runs paid search campaigns across Google Ads and Bing Ads for two product lines: **MCP Gateway** (targeting developers and AI teams) and **Data Monetization** (targeting data partnerships). Performance data lived in separate platforms with no unified view tied to pipeline.

Rather than building a traditional SQL/ETL pipeline, this analysis was conducted using **Claude as the analytical layer**, connected to live data sources via **Vendia's own MCP Gateway** — eating our own dog food while solving a real business problem.

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Claude (claude-sonnet)             │
│              Analytical + reasoning layer            │
└──────────────────────┬──────────────────────────────┘
                       │ MCP protocol
┌──────────────────────▼──────────────────────────────┐
│              Vendia MCP Gateway                      │
│         Managed MCP server infrastructure            │
│    Authentication, routing, rate limiting, logging   │
└──────┬───────────────┬───────────────┬──────────────┘
       │               │               │
┌──────▼──────┐ ┌──────▼──────┐ ┌─────▼───────┐
│ Google Ads  │ │  Bing Ads   │ │   HubSpot   │
│     API     │ │     API     │ │     CRM     │
└─────────────┘ └─────────────┘ └─────────────┘
```

Claude receives a structured prompt, calls tools exposed via the Vendia MCP Gateway, retrieves live data from ad platforms and CRM, and returns analysis — no data warehouse or ETL pipeline required.

---

## What This Repo Contains

| Folder | Contents |
|---|---|
| `mcp/` | Vendia MCP Gateway config — tools, auth, and routing |
| `prompts/` | Structured prompts used for each analysis |
| `scripts/` | Python wrappers that invoke Claude + MCP programmatically |
| `data/` | Anonymized sample data matching live data schema |

---

## Analyses Covered

### 1. CPL by Solution & Channel
Breaks down cost-per-lead across Google vs. Bing, MCP Gateway vs. Data Monetization, and by campaign. Identifies where budget is efficient and where it isn't.

→ [`prompts/cpl_analysis.md`](prompts/cpl_analysis.md) · [`scripts/run_cpl_analysis.py`](scripts/run_cpl_analysis.py)

### 2. Conversion Tracking Audit
Identified that HubSpot's "Book a Meeting" action was missing from Google Ads' primary conversion actions, causing Smart Bidding to optimize on incomplete signal. Claude was prompted to compare HubSpot lead counts against Google Ads conversion counts and flag discrepancies.

→ [`prompts/conversion_audit.md`](prompts/conversion_audit.md)

### 3. Google vs. Bing Channel Comparison
Weekly performance comparison across CPL, CTR, CVR, and CPC. Confirmed Bing delivered significantly lower CPL for MCP Gateway — actionable for budget reallocation.

→ [`prompts/channel_comparison.md`](prompts/channel_comparison.md)

### 4. Keyword Classification & Negative Strategy
Claude classified search terms by intent (branded, competitor, generic, informational, navigational) and flagged negative keyword candidates. Reduced wasted spend on informational and navigational queries.

→ [`prompts/keyword_classification.md`](prompts/keyword_classification.md) · [`scripts/run_keyword_classification.py`](scripts/run_keyword_classification.py)

---

## Key Findings

| Finding | Action |
|---|---|
| Bing CPL ~40% lower than Google for MCP Gateway | Shifted budget toward Bing |
| Google bidding excluded ~30% of actual lead volume | Fixed conversion action; improved Smart Bidding signal |
| ~25% of search terms were informational/navigational | Added as negatives; reduced wasted spend |
| Data Monetization CPL 2–3x higher than MCP Gateway | Paused broad match on Data Monetization campaigns |

---

## Why MCP + Claude Instead of SQL/ETL

- **Speed:** Analysis that would take days to pipeline took hours to prompt
- **Flexibility:** Claude can reason across data sources without a join — useful when schema varies between platforms
- **Dogfooding:** Using Vendia's MCP Gateway for internal marketing analytics directly informed product feedback and positioning
- **Auditability:** Prompts are version-controlled and reproducible — anyone can re-run the same analysis against fresh data

---

## Stack

- **AI:** Claude (claude-sonnet) via Anthropic API
- **MCP Infrastructure:** Vendia MCP Gateway
- **Data sources:** Google Ads API, Bing Ads API, HubSpot CRM
- **Orchestration:** Python (anthropic SDK)
