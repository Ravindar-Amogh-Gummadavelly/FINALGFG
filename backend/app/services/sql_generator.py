"""NL-to-SQL generation with validation and hallucination protection."""
import re
import logging
import sqlparse
import os

from app.services import llm_service, database_service

logger = logging.getLogger(__name__)

# Dangerous SQL patterns to block
DANGEROUS_PATTERNS = re.compile(
    r"\b(DROP|DELETE|INSERT|UPDATE|CREATE|ALTER|TRUNCATE|EXEC|EXECUTE|GRANT|REVOKE)\b",
    re.IGNORECASE,
)

# PROMPT MANAGEMENT
PROMPT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "prompts")

def load_prompt(filename: str) -> str:
    path = os.path.join(PROMPT_DIR, filename)
    with open(path, "r") as f:
        return f.read()

SQL_SYSTEM_PROMPT = load_prompt("sql_generator_system.txt")


def extract_sql_from_response(text: str) -> str:
    """Extract SQL from markdown code blocks or raw text."""
    # Try ```sql ... ``` or ```sqlite ... ``` blocks first
    match = re.search(r"```(?:sql|sqlite)\s*\n?(.*?)\n?\s*```", text, re.DOTALL | re.IGNORECASE)
    if match:
        extracted = match.group(1).strip()
    else:
        # Try generic ``` ... ``` blocks
        match = re.search(r"```\s*\n?(.*?)\n?\s*```", text, re.DOTALL)
        if match:
            extracted = match.group(1).strip()
        else:
            # Fallback: assume the whole response is SQL
            extracted = text.strip()
    
    # Strip any preamble inside or outside (e.g. "sqlite\nSELECT")
    cleaned = extracted.strip()
    cleaned = re.sub(r"^(?:sql|sqlite|SQL)[^\n]*\n", "", cleaned, flags=re.IGNORECASE).strip()
    
    # Clean up single-line prefixes without newline
    for prefix in ("sqlite", "sql"):
        if cleaned.lower().startswith(prefix):
            cleaned = cleaned[len(prefix):].lstrip(":").strip()
            
    if cleaned.upper().startswith("SELECT"):
        return cleaned

    # Very greedy fallback: look for SELECT ... FROM ...
    match = re.search(r"(SELECT\s+.*?\s+FROM\s+.*?(?:;|$))", cleaned, re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(1).strip()

    # Absolute fallback: if it contains SELECT, just extract from there
    if "SELECT" in cleaned.upper():
        idx = cleaned.upper().find("SELECT")
        return cleaned[idx:]
        
    return ""


def validate_sql(sql: str, available_tables: list[str]) -> dict:
    """
    Validate SQL for safety and correctness.
    Returns: {valid: bool, error: str|None, cleaned_sql: str}
    """
    if not sql:
        return {"valid": False, "error": "No SQL generated", "cleaned_sql": ""}

    # Check for dangerous patterns
    if DANGEROUS_PATTERNS.search(sql):
        return {"valid": False, "error": "Query contains forbidden operations (DROP/DELETE/INSERT/etc.)", "cleaned_sql": ""}

    # 1. Structural Check: Parentheses matching
    if sql.count("(") != sql.count(")"):
        return {"valid": False, "error": "Incomplete query: unmatched parentheses (often caused by AI output truncation)", "cleaned_sql": ""}

    # 2. Structural Check: Detect abrupt endings (truncation)
    # If a query ends with a keyword, it's likely truncated
    abrupt_end_keywords = [
        r"\bFROM\b", r"\bWHERE\b", r"\bAND\b", r"\bOR\b", r"\bBY\b", r"\bORDER\b", 
        r"\bGROUP\b", r"\bJOIN\b", r"\bON\b", r"\bLIMIT\b", r"\bOFFSET\b"
    ]
    trimmed_sql = sql.strip().strip(";").strip()
    last_word_match = re.search(r"(\b\w+\b)$", trimmed_sql, re.IGNORECASE)
    if last_word_match:
        last_word = last_word_match.group(1).upper()
        for kw_pattern in abrupt_end_keywords:
            if re.match(kw_pattern, last_word, re.IGNORECASE):
                return {"valid": False, "error": f"Incomplete query: ends abruptly with '{last_word}'", "cleaned_sql": ""}

    # Parse and validate syntax with sqlparse
    try:
        parsed = sqlparse.parse(sql)
        if not parsed:
            return {"valid": False, "error": "Could not parse SQL", "cleaned_sql": ""}

        stmt = parsed[0]
        if stmt.get_type() != "SELECT":
            return {"valid": False, "error": "Only SELECT queries are allowed", "cleaned_sql": ""}
            
        clean_sql = str(stmt).strip()
        while clean_sql.endswith(";"):
            clean_sql = clean_sql[:-1].strip()
        clean_sql += ";"
    except Exception as e:
        return {"valid": False, "error": f"SQL parse error: {str(e)}", "cleaned_sql": ""}

    return {"valid": True, "error": None, "cleaned_sql": clean_sql}


async def generate_sql(user_query: str, table_name: str = None, use_chat_key: bool = False) -> dict:
    """
    Full NL-to-SQL pipeline: prompt → LLM → extract → validate.
    Returns: {status, sql, error, confidence}
    """
    schema_context = database_service.get_schema_context()
    if "No tables" in schema_context:
        return {
            "status": "error",
            "sql": "",
            "error": "No tables found in database. Please upload a CSV first.",
            "confidence": 0.0,
        }

    available_tables = database_service.get_table_names()
    
    # Determine which table the user expects bounds for
    primary_table = table_name
    if not primary_table:
        primary_table = next((t for t in available_tables if t.startswith("uploaded_")), None)
    if not primary_table and available_tables:
        primary_table = available_tables[0]
    if not primary_table:
        primary_table = "data"

    # Build prompt
    prompt = SQL_SYSTEM_PROMPT.format(
        schema_context=schema_context,
        user_query=user_query,
        primary_table=primary_table
    )

    # Call LLM
    raw_response = await llm_service.generate_sql(prompt, user_query, use_chat_key=use_chat_key)
    if not raw_response:
        return {
            "status": "error",
            "sql": "",
            "error": "LLM did not return a response. Check GOOGLE_API_KEY configuration.",
            "confidence": 0.0,
        }

    # Check for LLM-level errors BEFORE attempting SQL extraction
    if raw_response.startswith("ERROR_QUOTA"):
        return {
            "status": "error",
            "sql": "",
            "error": "AI Rate Limit Reached. The system is under heavy load or quota is exhausted. Please wait a moment and try again.",
            "confidence": 0.0,
        }
    if raw_response.startswith("ERROR_TIMEOUT"):
        return {
            "status": "error",
            "sql": "",
            "error": "The AI model took too long to respond. Please try again.",
            "confidence": 0.0,
        }
    if raw_response.startswith("ERROR"):
        return {
            "status": "error",
            "sql": "",
            "error": f"AI generation failed: {raw_response[6:].strip()}",
            "confidence": 0.0,
        }

    logger.info(f"Raw LLM response: {raw_response}")
    # Extract SQL
    sql = extract_sql_from_response(raw_response)
    logger.info(f"Extracted SQL: {sql}")
    if not sql:
        error_msg = raw_response.strip()
        # If it looks like a natural language explanation from the LLM, return it without the technical prefix
        if len(error_msg) > 15 and not error_msg.upper().startswith("SELECT"):
            final_error = error_msg[:500]
        else:
            final_error = f"Could not extract SQL from LLM response: {raw_response[:200]}"
            
        return {
            "status": "error",
            "sql": "",
            "error": final_error,
            "confidence": 0.0,
        }

    # Validate
    available_tables = database_service.get_table_names()
    validation = validate_sql(sql, available_tables)

    if not validation["valid"]:
        return {
            "status": "error",
            "sql": sql,
            "error": validation["error"],
            "confidence": 0.0,
        }

    return {
        "status": "success",
        "sql": validation["cleaned_sql"],
        "error": None,
        "confidence": 0.9,
    }
