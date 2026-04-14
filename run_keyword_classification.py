"""
run_keyword_classification.py
------------------------------
Runs the keyword classification prompt against live search terms data
via Claude + Vendia MCP Gateway.

Outputs:
  - reports/keyword_classification_<date>.md  — full classification report
  - reports/negative_keywords_<date>.txt       — upload-ready negative keyword list

Usage:
    python scripts/run_keyword_classification.py --days 30
    python scripts/run_keyword_classification.py --campaign-ids 12345 67890

Dependencies:
    pip install anthropic
"""

import os
import re
import argparse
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

def load_prompt(path: str = "prompts/keyword_classification.md") -> str:
    text = Path(path).read_text()
    start = text.find("```\n") + 4
    end   = text.find("\n```", start)
    return text[start:end].strip()


# ------------------------------------------------------------------
# Run classification via Claude + Vendia MCP Gateway
# ------------------------------------------------------------------

def run_classification(date_range: str, campaign_ids: list[str] | None = None) -> str:
    client = anthropic.Anthropic()

    prompt = load_prompt()

    context = f"""
Account context:
- Google Ads Customer ID: {GOOGLE_ADS_CUSTOMER_ID}
- Bing Ads Account ID: {BING_ADS_ACCOUNT_ID}
- Date range: {date_range}
- Campaign IDs to include: {campaign_ids or "all campaigns"}

{prompt}
"""

    print(f"Running keyword classification for {date_range}...")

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

    output = "\n".join(
        block.text
        for block in response.content
        if hasattr(block, "text")
    )

    return output


# ------------------------------------------------------------------
# Extract negative keyword list from report
# ------------------------------------------------------------------

def extract_negatives(report: str) -> str:
    """
    Pull the negative keyword block from the Claude output.
    Looks for the section between [exact match negatives] and end of list.
    """
    match = re.search(
        r"(\[exact match negatives\].*?)(?=\n##|\Z)",
        report,
        re.DOTALL
    )
    return match.group(1).strip() if match else ""


# ------------------------------------------------------------------
# Save outputs
# ------------------------------------------------------------------

def save_outputs(report: str, date_str: str):
    OUTPUT_DIR.mkdir(exist_ok=True)

    report_path = OUTPUT_DIR / f"keyword_classification_{date_str}.md"
    report_path.write_text(f"# Keyword Classification — {date_str}\n\n{report}")
    print(f"Report saved: {report_path}")

    negatives = extract_negatives(report)
    if negatives:
        neg_path = OUTPUT_DIR / f"negative_keywords_{date_str}.txt"
        neg_path.write_text(negatives)
        print(f"Negative keywords saved: {neg_path}")
    else:
        print("No negative keyword block found in output — check report manually.")


# ------------------------------------------------------------------
# CLI
# ------------------------------------------------------------------

def parse_args():
    parser = argparse.ArgumentParser(
        description="Run keyword classification via Claude + MCP"
    )
    parser.add_argument("--days", type=int, default=30,
                        help="Trailing days for search terms report (default: 30)")
    parser.add_argument("--campaign-ids", nargs="+",
                        help="Specific campaign IDs to include (default: all)")
    return parser.parse_args()


def main():
    args = parse_args()

    end        = date.today()
    start      = end - timedelta(days=args.days)
    date_range = f"{start.isoformat()}/{end.isoformat()}"
    date_str   = end.isoformat()

    report = run_classification(date_range, campaign_ids=args.campaign_ids)
    save_outputs(report, date_str)
    print("\n" + report)


if __name__ == "__main__":
    main()
