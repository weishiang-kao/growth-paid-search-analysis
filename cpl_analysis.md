# Prompt: HubSpot Lead Analysis via Vendia MCP Gateway

## Purpose
Pull paid search leads from HubSpot CRM via Vendia's MCP Gateway and analyze
performance by campaign, channel, keyword, persona, and landing page.
This is the actual working prompt used for Vendia's paid search reporting.

## Infrastructure
- **MCP Gateway:** Vendia `sales_data` uni
- **HubSpot server ID:** `<hubspot-server-id>`
- **Auth:** OAuth via Vendia MCP Gateway SSO

## Tool Call Chain

### Step 1 — Discover available MCP servers
```json
Tool: sales_data:list-mcp-servers
Arguments: {}
```
Returns all connected MCP servers with their `gatewayId` and `displayName`.
Identify the HubSpot entry — `gatewayId: <hubspot-server-id>`.

---

### Step 2 — List available HubSpot tools
```json
Tool: sales_data:list-mcp-server-tools
Arguments: {
  "serverId": "<hubspot-server-id>"
}
```
Returns all tools exposed by the HubSpot MCP connection. Look for contact
search/filter tools that accept property filters and return contact records.

---

### Step 3 — Query HubSpot contacts (leads)
```json
Tool: sales_data:call-mcp-server-tool
Arguments: {
  "serverId": "<hubspot-server-id>",
  "toolName": "<hubspot_search_contacts_tool>",
  "toolArguments": {
    "properties": [
      "utm_term",
      "utm_campaign",
      "utm_source",
      "utm_medium",
      "utm_content",
      "jobtitle",
      "job_function",
      "createdate",
      "added_by_common_room"
    ],
    "filterGroups": [
      {
        "filters": [
          {
            "propertyName": "added_by_common_room",
            "operator": "NEQ",
            "value": "true"
          },
          {
            "propertyName": "utm_source",
            "operator": "HAS_PROPERTY"
          }
        ]
      }
    ]
  }
}
```

---

## Prompt

```
You are a demand generation analyst at a B2B SaaS company.
Use the Vendia sales_data MCP connection to query HubSpot for leads.

**Step 1 — Pull leads**
In Vendia sales_data, look at the HubSpot MCP connection for leads generated.

Only use these HubSpot properties for campaign information:
- utm_term      → keyword that triggered the ad
- utm_campaign  → ad campaign (see mapping below)
- utm_source    → channel that generated the lead (google, bing, etc.)
- utm_medium    → channel type (paid_search, paid_social, etc.)
- utm_content   → page the user first landed on

Campaign mapping (utm_campaign → campaign name):
- genai_nonus         → Vendia_GenAI_Website
- genai_us            → Vendia_GenAI_Website_US_Only
- genai_awareness     → Vendia_GenAI_Website_Awareness
- genai_s3_nonus      → Vendia_MCP-S3_Website_Awareness

Use jobtitle and job_function for persona classification.
Use createdate to determine when the leads were generated.
Exclude contacts where added_by_common_room: "true".

**Step 2 — Summarize by campaign**
For each utm_campaign value (use the mapped campaign name):
- Total leads
- Lead breakdown by utm_source (google, bing, etc.)
- Top utm_term values by lead volume
- Most common utm_content (landing pages)

**Step 3 — Persona breakdown**
Using jobtitle and job_function, classify leads into:
- Practitioner (Engineer, Developer, Architect, Data Engineer, etc.)
- Buyer (VP, Director, Head of, C-suite)
- Other / Unclassified

Report persona mix per campaign.

**Step 4 — Time series**
Group leads by createdate (weekly buckets).
Show lead volume trend by campaign over the available date range.

**Step 5 — Output**
Return:
1. Summary table: Campaign | Total Leads | Top Channel | Top Keyword | Top Landing Page
2. Persona mix table: Campaign | Practitioner % | Buyer % | Other %
3. Weekly trend table: Week | Campaign | Leads
4. 3–5 observations: what's working, what's not, and one recommended action
```

---

## Campaign Reference

| utm_campaign | Mapped Campaign Name |
|---|---|
| genai_nonus | Vendia_GenAI_Website |
| genai_us | Vendia_GenAI_Website_US_Only |
| genai_awareness | Vendia_GenAI_Website_Awareness |
| genai_s3_nonus | Vendia_MCP-S3_Website_Awareness |

## Expected Output Format

```markdown
## HubSpot Lead Analysis — [DATE RANGE]

### By Campaign
| Campaign | Total Leads | Top Channel | Top Keyword | Top Landing Page |
|---|---|---|---|---|
| Vendia_GenAI_Website | XX | google | mcp gateway | /mcp-gateway |

### Persona Mix
| Campaign | Practitioner % | Buyer % | Other % |
|---|---|---|---|

### Weekly Trend
| Week | Campaign | Leads |
|---|---|---|

### Observations
1. ...
```

## Notes
- `added_by_common_room: "true"` contacts are community/intent data imports,
  not paid leads — always exclude from paid campaign analysis.
- HubSpot is the source of truth for lead counts. Do not use Google Ads or
  Bing Ads in-platform conversion counts for CPL calculations.
- UTM properties may be null for direct or organic contacts — filter to
  records where utm_source is present to scope to paid leads only.
