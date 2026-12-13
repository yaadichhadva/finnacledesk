"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
import sys
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """No inputs: the tool reads who is asking from the request's meta."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    This tool takes no input. It reads who is asking from the system (the request's meta),
    never from the AI model.

    Returns: A JSON list of the asker's expense claims, sorted newest first (most recent
    submitted_on date first). Each claim is an object with these fields:
    - claim_id: string, the unique claim identifier (e.g. "EXP-0033")
    - employee_id: string, the employee who submitted the claim (e.g. "E017")
    - expense_date: string in YYYY-MM-DD format, when the expense occurred
    - vendor: string, where the money was spent
    - category: string, the expense type (e.g. "meal", "local_conveyance", "client_entertainment")
    - amount: integer, the expense amount in rupees (e.g. 4200)
    - status: string, the claim status (e.g. "approved", "pending")
    - decided_by: string, who approved or rejected the claim (may be empty for pending claims)
    - submitted_on: string in YYYY-MM-DD format, when the claim was submitted

    If the employee has no claims, returns an empty list [].
    """
    # Step 4: Read and validate the asker from context
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker_id:
        raise ValueError("Missing asker: the request's meta must include asker_id")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 5: Validate the CSV file exists
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Claims data not found: {csv_path}")
    
    # Step 6: Read and filter the CSV
    claims = []
    try:
        with open(csv_path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("employee_id") == asker_id:
                    try:
                        # Step 7: Convert amounts to integers
                        row["amount"] = int(row["amount"])
                        claims.append(row)
                    except (ValueError, KeyError) as e:
                        # Malformed row: skip it and log
                        logger.warning("Skipping malformed claim row for %s: %s", asker_id, e)
                        continue
    except Exception as e:
        logger.error("Error reading claims CSV: %s", e)
        raise
    
    # Step 8: Sort claims newest first
    claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    # Step 9: Return as JSON
    return json.dumps(claims, ensure_ascii=False)

