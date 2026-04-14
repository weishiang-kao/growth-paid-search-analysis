"""
run_cpl_analysis.py
--------------------
Runs the CPL analysis prompt against live data via Claude + Vendia MCP Gateway.
Outputs a markdown report and saves it to reports/.

Usage:
    python scripts/run_cpl_analysis.py --days 90
    python scripts/run_cpl_analysis.py --start 2026-01-01 --end 2026-03-31

Dependencies:
    pip install anthropic python-dateutil
"""

import os
import argparse
import json
from datetime import date, timedelta
from pathlib import Path
import anthropic


# ------------------------------------------------------------------
# Config
# ------------------------------------------------------------------

VENDIA_MCP_URL = os.environ.get(
    "VENDIA_MCP_URL",
    "https://mcpserver.<your-uni-id>.unis.vendia.com/mcp"
)

GOOGLE_ADS_CUSTOMER_ID = os.environ.get("GOOGLE_ADS_CUSTOMER_ID", "")
BING_ADS_ACCOUNT_ID    = os.environ.get("BING_ADS_ACCOUNT_ID", "")

MODEL = "claude-sonnet-4-20250514"
OUTPUT_DIR = Path("reports")


# ------------------------------------------------------------------
# Prompt loader
# ------------------------------------------------------------------

def load_prompt(path: str = "prompts/cpl_analysis.md") -> str:
    """Extract the prompt block from the markdown file."""
    text = Path(path).read_text()
    # Pull content between the first ``` code fence pair
    start = text.find("```\n") + 4
    end   = text.find("\n```", start)
    return text[start:end].strip()


# ------------------------------------------------------------------
# Build user message with date range injected
# ------------------------------------------------------------------

def build_message(prompt: str, date_range: str) -> str:
    return prompt.replace("<START_DATE>/<END_DATE>", date_range)


# ------------------------------------------------------------------
# Run analysis via Claude + Vendia MCP Gateway
# ------------------------------------------------------------------

def run_analysis(date_range: str) -> str:
    client = anthropic.Anthropic()

    raw_prompt = load_prompt()
    user_message = build_message(raw_prompt, date_range)

    # Inject account IDs into the message context
    context = f"""
Account context:
- Google Ads Customer ID: {GOOGLE_ADS_CUSTOMER_ID}
- Bing Ads Account ID: {BING_ADS_ACCOUNT_ID}
- Date range: {date_range}

{user_message}
"""

    print(f"Running CPL analysis for {date_range}...")

    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=4096,
        messages=[{"role": "user", "content": context}],
        mcp_servers=[
            {
                "type": "url",
                "url": VENDIA_MCP_URL,
                "name": "vendia-mcp-gateway",
            }
        ],
        betas=["mcp-client-2025-04-04"],
    )

    # Extract text from response content blocks
    output = "\n".join(
        block.text
        for block in response.content
        if hasattr(block, "text")
    )

    return output


# ------------------------------------------------------------------
# Save report
# ------------------------------------------------------------------

def save_report(content: str, date_range: str) -> Path:
    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"cpl_analysis_{date_range.replace('/', '_')}.md"
    path = OUTPUT_DIR / filename
    path.write_text(f"# CPL Analysis — {date_range}\n\n{content}")
    print(f"Report saved: {path}")
    return path


# ------------------------------------------------------------------
# CLI
# ------------------------------------------------------------------

def parse_args():
    parser = argparse.ArgumentParser(description="Run CPL analysis via Claude + MCP")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--days", type=int, default=90,
                       help="Number of trailing days to analyze (default: 90)")
    group.add_argument("--start", type=str, help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", type=str, help="End date (YYYY-MM-DD), used with --start")
    return parser.parse_args()


def main():
    args = parse_args()

    if args.start:
        date_range = f"{args.start}/{args.end or date.today().isoformat()}"
    else:
        end   = date.today()
        start = end - timedelta(days=args.days)
        date_range = f"{start.isoformat()}/{end.isoformat()}"

    result = run_analysis(date_range)
    save_report(result, date_range)
    print("\n" + result)


if __name__ == "__main__":
    main()
