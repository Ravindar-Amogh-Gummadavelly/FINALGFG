import asyncio
import json
from app.services import llm_service
from app.services import database_service
from app.services.sql_generator import SQL_SYSTEM_PROMPT, extract_sql_from_response

async def main():
    query = "Show monthly revenue trends"
    schema = database_service.get_schema_context()
    prompt = SQL_SYSTEM_PROMPT.format(schema_context=schema, user_query=query, primary_table="uploaded_test")
    
    for i in range(3):
        print(f"--- ATTEMPT {i} ---")
        try:
            raw = await llm_service.generate_sql(prompt, query)
            print("RAW:\n", raw)
            ext = extract_sql_from_response(raw)
            print("EXTRACTED:\n", ext)
        except Exception as e:
            print("ERROR:", e)
        await asyncio.sleep(6)

if __name__ == '__main__':
    asyncio.run(main())
