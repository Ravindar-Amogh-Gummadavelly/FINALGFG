"""NL-to-SQL generation with validation and hallucination protection."""
import re
import logging
import sqlparse

from app.services import llm_service, database_service

logger = logging.getLogger(__name__)

# Dangerous SQL patterns to block
DANGEROUS_PATTERNS = re.compile(
    r"\b(DROP|DELETE|INSERT|UPDATE|CREATE|ALTER|TRUNCATE|EXEC|EXECUTE|GRANT|REVOKE)\b",
    re.IGNORECASE,
)

SQL_SYSTEM_PROMPT = """You are an expert SQL analyst specializing in data transformation and analysis.
Your task is to convert natural language business questions into accurate, safe,
and efficient SQLite queries.

=== DATABASE SCHEMA ===
{schema_context}

=== CRITICAL SAFETY RULES ===
1. ONLY SELECT statements allowed
2. NO INSERT, UPDATE, DELETE, DROP, CREATE, ALTER commands
3. Always use table aliases when helpful
4. Never use subqueries unless absolutely necessary
5. Always include ORDER BY for deterministic results
6. Always use LIMIT 10000 to prevent memory overload
7. Handle NULL values explicitly (use COALESCE)
8. Use proper SQLite date functions: strftime()
9. Format currency with 2 decimal places using ROUND()
10. Use column names EXACTLY as they appear in the schema

=== IMPORTANT NOTES ===
- For date filtering use strftime() — e.g. strftime('%m', Date)
- Use CAST() for type conversions
- Always quote column names that contain special characters
- Available aggregate functions: SUM, AVG, COUNT, MIN, MAX, GROUP_CONCAT
- CRITICAL: ALWAYS prefer querying from tables inside the schema that start with "uploaded_" as they contain the user's specific dataset!

=== EXAMPLES ===

User: "Show me total revenue by campaign type"
SQL:
```sql
SELECT Campaign_Type, SUM(Revenue) as total_revenue, COUNT(*) as campaign_count
FROM {primary_table}
GROUP BY Campaign_Type
ORDER BY total_revenue DESC
LIMIT 10000;
```

User: "Which channel gives the best ROI?"
SQL:
```sql
SELECT Channel_Used, ROUND(AVG(ROI), 2) as avg_roi, SUM(Revenue) as total_revenue
FROM {primary_table}
GROUP BY Channel_Used
ORDER BY avg_roi DESC
LIMIT 10000;
```

User: "Show monthly revenue trends"
SQL:
```sql
SELECT strftime('%Y-%m', Date) as month, SUM(Revenue) as total_revenue, AVG(Engagement_Score) as avg_engagement
FROM {primary_table}
GROUP BY month
ORDER BY month ASC
LIMIT 10000;
```

User: "Compare conversions across audience segments"
SQL:
```sql
SELECT Target_Audience, SUM(Conversions) as total_conversions, SUM(Leads) as total_leads, ROUND(SUM(Conversions)*100.0/SUM(Leads), 2) as conversion_rate
FROM {primary_table}
GROUP BY Target_Audience
ORDER BY total_conversions DESC
LIMIT 10000;
```

=== OUTPUT FORMAT ===
Return ONLY the SQL query wrapped in ```sql code blocks.
No explanations. No suggestions. No alternate queries.

=== USER QUERY ===
{user_query}"""


def extract_sql_from_response(text: str) -> str:
    """Extract SQL from markdown code blocks or raw text."""
    # Try ```sql ... ``` blocks first
    match = re.search(r"```sql\s*\n?(.*?)\n?\s*```", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Try ``` ... ``` blocks
    match = re.search(r"```\s*\n?(.*?)\n?\s*```", text, re.DOTALL)
    if match:
        return match.group(1).strip()

    # Fallback: assume the whole response is SQL
    cleaned = text.strip()
    
    # Remove hallucinatory prefixes like "sql\n" or "sql " or just "sql"
    if cleaned.lower().startswith("sql"):
        cleaned = cleaned[3:].strip()
        
    if cleaned.upper().startswith("SELECT"):
        return cleaned

    # Very greedy fallback: look for SELECT ...
    match = re.search(r"(SELECT\s+.*?\s+FROM\s+.*?(?:;|$))", cleaned, re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(1).strip()

    # Absolute fallback: if it contains SELECT, just return it without the 'sql' prefix if present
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

    # Parse and validate syntax
    try:
        parsed = sqlparse.parse(sql)
        if not parsed:
            return {"valid": False, "error": "Could not parse SQL", "cleaned_sql": ""}

        stmt = parsed[0]
        if stmt.get_type() != "SELECT":
            return {"valid": False, "error": "Only SELECT queries are allowed", "cleaned_sql": ""}
    except Exception as e:
        return {"valid": False, "error": f"SQL parse error: {str(e)}", "cleaned_sql": ""}

    # Ensure LIMIT exists
    if "LIMIT" not in sql.upper():
        sql = sql.rstrip(";").strip() + " LIMIT 10000;"

    if not sql.endswith(";"):
        sql += ";"

    return {"valid": True, "error": None, "cleaned_sql": sql}


async def generate_sql(user_query: str, table_name: str = None) -> dict:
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
    raw_response = await llm_service.generate_sql(prompt, user_query)
    if not raw_response:
        return {
            "status": "error",
            "sql": "",
            "error": "LLM did not return a response. Check GOOGLE_API_KEY configuration.",
            "confidence": 0.0,
        }

    # Extract SQL
    sql = extract_sql_from_response(raw_response)
    if not sql:
        return {
            "status": "error",
            "sql": "",
            "error": f"Could not extract SQL from LLM response: {raw_response[:200]}",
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
