import logging
import azure.functions as func
import openai
import json
from decimal import Decimal
import os
import snowflake.connector
from snowflake.connector import connect
import requests

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

@app.route(route="nlptosflakeaz")
def nlptosflakeaz(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Python HTTP trigger function processed a request.')
    try:
        # Extract and process the natural language query from the HTTP request
        req_body = req.get_json()
        natural_query = req_body.get('query')

        # Use Azure OpenAI to convert natural language to SQL
        sql_query = process_natural_language_to_sql(natural_query)
        sql_query = clean_sql_query(sql_query)

        # Execute SQL query
        data = execute_sql_query(sql_query)

        # Pass the natural query for context
        summary = generate_natural_language_summary(data, natural_query)

        # Return the query results as a JSON response
        return func.HttpResponse(body=json.dumps(summary, default=str), status_code=200)
    except Exception as e:
        return func.HttpResponse("Error processing request: " + str(e), status_code=500)

def process_natural_language_to_sql(natural_query):
    openai.api_type = "azure"
    openai.api_base = os.getenv("AZURE_OPENAI_ENDPOINT") 
    openai.api_version = "2023-05-15"
    openai.api_key = os.getenv("AZURE_OPENAI_KEY")
  
# Set the context for the AI model
    context = (
    "You are an SQL assistant. Generate SQL queries for SQL Server without providing explanation or any formatting like Markdown or special characters. "
    "The database contains a table named SALESDB with columns SALEID, CUSTOMERTYPE, CUSTOMERNAME, PRODUCT,	QUANTITY, UNITPRICE_$, NUMBER, TOTALPRICE_$, SALEDATE DATE"
    "Your task is to translate natural language requests into SQL queries only"
    );  
    
    # Combine context with the user's natural language query
    # prompt = f"{context} Convert the following user request into an SQL query: '{natural_query}'"

    response = openai.chat.completions.create(
        model="krjw-gpt35t",  # Ensure you are using an appropriate model
        messages=[
            {"role": "system", "content": context},
            {"role": "user", "content": natural_query}
        ]
    )
    # Correct way to access the latest message content
    sql_query = response.choices[0].message.content.strip()
    return sql_query

def clean_sql_query(sql_query):
    # Remove Markdown code block syntax and any other non-SQL characters
    sql_query = sql_query.replace('```sql', '').replace('```', '').strip()
    return sql_query

def execute_sql_query(sql_query):
    """Executes an SQL query on a Snowflake database."""
    # Configuration details pulled from environment variables
    user = os.getenv("SNOWFLAKE_USER")
    password = os.getenv('SNOWFLAKE_PASSWORD')
    account = os.getenv('SNOWFLAKE_ACCOUNT')
    warehouse = os.getenv('SNOWFLAKE_WAREHOUSE')
    database = os.getenv('SNOWFLAKE_DATABASE')
    schema = os.getenv('SNOWFLAKE_SCHEMA')
    
    print("Executing SQL Query:", sql_query)  # Log the query

    # Connect to Snowflake
    conn = snowflake.connector.connect(
        user=user,
        password=password,
        account=account,
        warehouse=warehouse,
        database=database,
        schema=schema
    )

    try:
        cursor = conn.cursor()
        cursor.execute(sql_query)
        columns = [column[0] for column in cursor.description]
        results = [dict(zip(columns, [float(item) if isinstance(item, Decimal) else item for item in row])) for row in cursor.fetchall()]
    finally:
        cursor.close()
        conn.close()
    
    return results

def generate_natural_language_summary(data, natural_query):
    if not data:
        return "No data was returned from the database."

    # Create a more detailed description of the data
    data_description = json.dumps(data, indent=2)  # Nicely format the data for clarity

    # Construct a detailed prompt
    prompt = (f"The user asked: '{natural_query}'. The SQL query returned the following data (formatted as JSON for clarity):\n{data_description}\n"
              "Please summarize this information in a concise, informative natural language response.")

    openai.api_type = "azure"
    openai.api_base = os.getenv("AZURE_OPENAI_ENDPOINT") 
    openai.api_version = "2023-05-15"
    openai.api_key = os.getenv("AZURE_OPENAI_KEY")

    # Generate natural language summary using OpenAI
    context2 = (
    f"The user asked: '{natural_query}.'The SQL query returned the following data (formatted as JSON for clarity):\n{data_description}\n"
    "Please summarize the information in a concise, informative natural language response. User does not need to know about the table information"
    "The database contains a table named TABLE SALESDB with columns SALEID NUMBER, CUSTOMERTYPE, CUSTOMERNAME, PRODUCT,	QUANTITY, UNITPRICE_$, NUMBER, TOTALPRICE_$, SALEDATE DATE. Your task is to translate this to natural language response."
    )

    response = openai.chat.completions.create(
       model="krjw-gpt35t",  # Ensure you are using an appropriate model
        messages=[
            {"role": "system", "content": context2},
            {"role": "user", "content": data_description}
        ]
    )
    summary = response.choices[0].message.content.strip()
    print (summary)
    return summary
