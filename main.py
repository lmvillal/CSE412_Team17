# Ourairports database program with llm integration
# CSE412 - Database Project Phase 3
# 12/2/2026
# Zachary Brymer
# Luis Villalobos
# Vadim Nosenko

import json
import os
import re
import sys

import psycopg2
from dotenv import load_dotenv
from google import genai
from google.genai import types


# =============== Settings ======================

# Get api keys and settigns from .env file.
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

DATABASE_HOST = os.getenv("DATABASE_HOST", "localhost")
DATABASE_PORT = os.getenv("DATABASE_PORT", "5432")
DATABASE_NAME = os.getenv("DATABASE_NAME", "ourairports")
DATABASE_USER = os.getenv("DATABASE_USER", "ourairports_reader")
DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD", "")
DATABASE_SCHEMA = os.getenv("DATABASE_SCHEMA", "public")

# Make sure the responses do not overflow the llm's context window.
MAX_ROWS = 50
MAX_OUTPUT_CHARACTERS = 10000
QUERY_TIMEOUT_MS = 30000
MAX_TOOL_TRIES = 5


# =============== LLM Instructions ======================

# Create rules for the LLM to follow and guidlines on how it should interact with the database and respond to the user.
LLM_INSTRUCTIONS = """
Your job is to run sql queries on the ourairports postgresql database to find information based on what the user asks for.

DATABASE RULES:

  1. Use the database tools for questions asking for information from the database.
  2. Always call get_database_schema one time first for every question the user asks so that you can understand the schema, but do not run the CREATE TABLE command.
  3. After understanding the returned schema, use search_metadata when names, abbreviations, spelling, or other terms need to be matched to actual database values.
  4. After understanding the returned schema, use execute_sql to answer questions about records in the database.
  5. Only perform queries using SELECT statements. Do not try using INSERT, UPDATE, DELETE, CREATE, DROP, ALTER, or any other operations.
  6. Provide the user with the actual table and column names in the schema, and values in the database for your answers.
  7. If you cannot get an answer or valid results from the database, let the user know that you can't answer properly.
  8. For a question asking only about the database structure, use the schema information instead of running queries on the database.
  9. Provide the user with the SELECT statement used before giving the results if one was used.
  10. Do not overexplain answers and be direct and not overly conversational.
""".strip()


# =============== Initial Connection and LLM Table Formatting  ======================

# Start a new postgresql connection to the database using the parameters in the .env file.
def connect_to_database():
    
    return psycopg2.connect(
    
        host=DATABASE_HOST,
        port=DATABASE_PORT,
        dbname=DATABASE_NAME,
        user=DATABASE_USER,
        password=DATABASE_PASSWORD,
        connect_timeout=10,
        application_name="Ourairports LLM Enhanced Database",
        
    )

# Modify quotes in a database identifier for building properly formatted schema text.
def quote_identifier(name):

    return '"' + str(name).replace('"', '""') + '"'

# Format markdown table to return to the LLM.
def make_markdown_table(headers, rows, max_characters=MAX_OUTPUT_CHARACTERS):

    if not rows:
        
        return "(No rows found.)"

    header_line = "| " + " | ".join(clean_cell(item) for item in headers) + " |"
    divider_line = "| " + " | ".join("---" for _ in headers) + " |"
    output_lines = [header_line, divider_line]

    for row in rows:
        
        line = "| " + " | ".join(clean_cell(item) for item in row) + " |"
        
        # Stop before the table exceeds the character limit.
        if sum(len(item) + 1 for item in output_lines) + len(line) > max_characters:
            
            output_lines.append("| ... | (Character limit reached.) |")
            break
            
        output_lines.append(line)

    return "\n".join(output_lines)
    
# Prevent values containing a pipe or newline from breaking the table.
def clean_cell(value):
        
    if value is None:
        
        return "NULL"
            
    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ")



# =============== LLM Tools ======================

# Return all database schema information as SQL queries.
def get_database_schema():

    connection = connect_to_database()

    try:
        
        with connection:
            
            with connection.cursor() as cursor:
                
                # Get the tables using postgresql's internal pg_catalog.
                cursor.execute(
                    """
                    SELECT table_name
                    FROM information_schema.tables
                    WHERE table_schema = %s
                      AND table_type = 'BASE TABLE'
                    ORDER BY table_name;
                    """,
                    (DATABASE_SCHEMA,),
                )
                table_names = [row[0] for row in cursor.fetchall()]

                if not table_names:
                    
                    return "No tables were found in the database schema " + DATABASE_SCHEMA

                # Get each information on each column.
                cursor.execute(
                    """
                    SELECT table_name, column_name, data_type,
                           character_maximum_length, numeric_precision,
                           numeric_scale, is_nullable, column_default
                    FROM information_schema.columns
                    WHERE table_schema = %s
                    ORDER BY table_name, ordinal_position;
                    """,
                    (DATABASE_SCHEMA,),
                )
                columns_by_table = {}
                
                for row in cursor.fetchall():
                    
                    columns_by_table.setdefault(row[0], []).append(row[1:])

                # Get all key information and constraints.
                cursor.execute(
                    """
                    SELECT table_object.relname,
                           pg_catalog.pg_get_constraintdef(constraint_object.oid)
                    FROM pg_catalog.pg_constraint AS constraint_object
                    JOIN pg_catalog.pg_class AS table_object
                      ON table_object.oid = constraint_object.conrelid
                    JOIN pg_catalog.pg_namespace AS schema_object
                      ON schema_object.oid = table_object.relnamespace
                    WHERE schema_object.nspname = %s
                      AND constraint_object.contype IN ('p', 'f', 'u', 'c')
                    ORDER BY table_object.relname, constraint_object.conname;
                    """,
                    (DATABASE_SCHEMA,),
                )
                constraints_by_table = {}
                
                for table_name, definition in cursor.fetchall():
                    
                    constraints_by_table.setdefault(table_name, []).append(definition)

        # Build Data Definition Language text from the table information.
        ddl_statements = []
        
        for table_name in table_names:
            
            definitions = []

            for column in columns_by_table.get(table_name, []):
                
                (column_name, data_type, char_length, precision, scale,
                 is_nullable, default_value) = column

                # Get the proper method of display for each data type.
                if data_type == "character varying" and char_length:
                    
                    display_type = "VARCHAR({})".format(char_length)
                    
                elif data_type == "character" and char_length:
                    
                    display_type = "CHAR({})".format(char_length)
                    
                elif data_type == "numeric" and precision is not None:
                    
                    display_type = "NUMERIC({}, {})".format(precision, scale or 0)
                    
                else:
                    
                    display_type = data_type.upper()

                # Construct definition using column name, type of variable, and proper sql quote formatting.
                definition = "    {} {}".format(quote_identifier(column_name), display_type)
                
                # Add more information to definition
                if is_nullable == "NO":
                    
                    definition += " NOT NULL"
                    
                if default_value:
                    
                    definition += " DEFAULT " + str(default_value)
                    
                definitions.append(definition)

            # Definitions for foreign-key relationships.
            for constraint in constraints_by_table.get(table_name, []):
                
                definitions.append("    " + constraint)

            table_ddl = "CREATE TABLE {}.{} (\n{}\n);".format(
            
                quote_identifier(DATABASE_SCHEMA),
                quote_identifier(table_name),
                ",\n".join(definitions),
                
            )
            ddl_statements.append(table_ddl)

        return "\n\n".join(ddl_statements)

    finally:
        connection.close()


# Search table row values to find matching known values from user provided keywords
def search_metadata(keywords):

    if not isinstance(keywords, str) or not keywords.strip():
        
        return "Please provide a non-empty keyword to search for."

    pattern = "%" + keywords.strip() + "%"

    # Table and column names from database schema. User keyword is passed as a SQL parameter.
    searchable_columns = {
    
        "country": ["code", "name", "keywords"],
        "region": ["code", "local_code", "name", "iso_country", "keywords"],
        "airport": [
            "ident", "type", "name", "municipality", "iso_country",
            "iso_region", "gps_code", "icao_code", "iata_code", "local_code",
        ],
        "runway": ["airport_ident", "surface"],
        "frequency": ["airport_ident", "type", "description"],
        "navaid": ["ident", "name", "type", "iso_country", "associated_airport"],
        
    }

    # Build select statements using ILIKE to search columns.
    select_parts = []
    parameters = []
    
    for table_name, column_names in searchable_columns.items():
        
        for column_name in column_names:
            
            select_parts.append(
                "SELECT %s AS table_name, %s AS column_name, "
                "{0}::text AS matched_value "
                "FROM {1}.{2} WHERE {0}::text ILIKE %s".format(
                    quote_identifier(column_name), quote_identifier(DATABASE_SCHEMA),
                    quote_identifier(table_name)
                )
            )
            parameters.extend([table_name, column_name, pattern])

    # Create full search query.
    search_query = (
        "SELECT DISTINCT table_name, column_name, matched_value "
        "FROM (" + " UNION ALL ".join(select_parts) + ") AS matches "
        "ORDER BY table_name, column_name, matched_value LIMIT 100"
    )

    connection = connect_to_database()

    # Actually search in the database for the distinct matching rows and return them to the LLM.
    try:
        
        with connection:
            
            with connection.cursor() as cursor:
                
                cursor.execute("SET TRANSACTION READ ONLY;")
                cursor.execute("SET LOCAL statement_timeout = '{}ms';".format(QUERY_TIMEOUT_MS))
                cursor.execute(search_query, parameters)
                rows = cursor.fetchall()
                
                return make_markdown_table(["table_name", "column_name", "matched_value"], rows)
                
    finally:
        
        connection.close()


# Build SELECT sql queries that will be executed on the actual database and provide the LLM with data to answer the user's questions.
def execute_sql(query):

    if not isinstance(query, str) or not query.strip():
        
        return "SQL error: the query was empty."

    clean_query = query.strip()

    # Check if multiple semicolons are is the LLM's query and only accept 1 statement.
    if clean_query.endswith(";"):
        
        clean_query = clean_query[:-1].strip()
        
    if ";" in clean_query:
        
        return "SQL rejected: only one SQL statement is allowed."

    # Make sure only SELECT statements can be executed.
    if not re.match(r"^SELECT\b", clean_query, flags=re.IGNORECASE):
        
        return "SQL rejected: only SELECT statements are allowed."
        
    if re.search(r"\bSELECT\s+INTO\b", clean_query, flags=re.IGNORECASE):
        
        return "SQL rejected: SELECT INTO is not allowed."
        
    if re.search(
    
        r"\bFOR\s+(UPDATE|SHARE|NO\s+KEY\s+UPDATE|KEY\s+SHARE)\b",
        clean_query,
        flags=re.IGNORECASE,
        
    ):
        return "SQL rejected: row-locking SELECT statements are not allowed."

    connection = connect_to_database()
    
    try:
        
        with connection:
            
            with connection.cursor() as cursor:
                
                # Enforce read-only mode.
                cursor.execute("SET TRANSACTION READ ONLY;")
                cursor.execute("SET LOCAL statement_timeout = '{}ms';".format(QUERY_TIMEOUT_MS))

                # Wrap the requested query to cap the number of rows returned.
                limited_query = ("SELECT * FROM ({}) AS llm_query_result LIMIT %s".format(clean_query))
                
                # Execute SELECT query on the database.
                cursor.execute(limited_query, (MAX_ROWS + 1,))

                # Format output as markdown table.
                headers = [description[0] for description in cursor.description]
                rows = cursor.fetchmany(MAX_ROWS + 1)
                was_truncated = len(rows) > MAX_ROWS
                rows = rows[:MAX_ROWS]

                result = make_markdown_table(headers, rows)
                
                if was_truncated:
                    
                    result += "\n\n[Only the first {} rows are shown.]".format(MAX_ROWS)

                return result

    finally:
        
        connection.close()



# =============== LLM Tool Declarations ======================

# LLM receives descriptions of each LLM tool so it can decide which to call when.

# get_database_schema tool
SCHEMA_TOOL = types.Tool(

    function_declarations=[
    
        types.FunctionDeclaration(
        
            name="get_database_schema",
            description=(
                "Returns all tables, columns, data types, primary keys, "
                "unique constraints, and foreign-key relationships in the database. Takes no arguments."
            ),
            parameters_json_schema={
                "type": "object",
                "properties": {},
            },
        )
        
    ]
    
)

# search_metadata tool
METADATA_TOOL = types.Tool(

    function_declarations=[
    
        types.FunctionDeclaration(
        
            name="search_metadata",
            description=(
                "Search known country, region, airport, runway, frequency, and navaid text values."
                "Use it to understand other names, codes, or abbreviations used by the user."
            ),
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "keywords": {
                        "type": "string",
                        "description": "A name, abbreviation, airport code, or other search term.",
                    }
                },
                "required": ["keywords"],
            },
        )
        
    ]
    
)

# execute_sql tool
SQL_TOOL = types.Tool(

    function_declarations=[
    
        types.FunctionDeclaration(
        
            name="execute_sql",
            description=(
                "Execute a single SELECT statement on the database. Do not use "
                "INSERT, UPDATE, DELETE, DDL, CTEs, or multiple statements."
            ),
            parameters_json_schema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "One SQL SELECT statement, using the actual schema and columns found in the database.",
                    }
                },
                "required": ["query"],
            },
        )
        
    ]
    
)


# =============== Execute LLM Tools ======================

#Run one requested tool, show its arguments/output, and return the result.
def run_tool_and_display(tool_name, arguments):
    
    #print("\n" + "-" * 72)
    #print("TOOL CALL: " + tool_name)
    #print("ARGUMENTS: " + json.dumps(arguments, indent=2, ensure_ascii=False))

    try:
        
        if tool_name == "get_database_schema":
            
            result = get_database_schema()

        elif tool_name == "search_metadata":
            
            result = search_metadata(arguments.get("keywords", ""))

        elif tool_name == "execute_sql":
            
            requested_query = arguments.get("query", "")
            #print("\nSELECT STATEMENT REQUESTED:\n" + str(requested_query))
            result = execute_sql(requested_query)
            
            # Tool output hidden but can be printed here.
            #print("\nSELECT OUTPUT:\n" + result)

        else:
            
            result = "Tool Error: unknown tool name: " + str(tool_name)

    except Exception as error:
        
        # Return errors to LLM.
        result = "Tool execution error: {}".format(error)

    # Tool output hidden but can be printed here.
    #if tool_name != "execute_sql":
        
        #print("\nTOOL OUTPUT:\n" + str(result))

    #print("-" * 72)
    
    return str(result)

# Check for and get LLM's reply.
def get_candidate_content(response):
    
    if response.candidates:
        
        return response.candidates[0].content
        
    return None


# Handles the LLM choosing an LLM tool to use and invoking it.
def ask_gemini(client, user_question, chat_history):

    working_history = list(chat_history)
    all_tools = [SCHEMA_TOOL, METADATA_TOOL, SQL_TOOL]

    user_content = types.Content(
        role="user",
        parts=[types.Part.from_text(text=user_question)],
    )
    working_history.append(user_content)

    # Force get_database_schema first while keeping all tools declared.
    schema_response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=working_history,
        config=types.GenerateContentConfig(
            system_instruction=LLM_INSTRUCTIONS,
            tools=all_tools,
            tool_config=types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(
                    mode="ANY",
                    allowed_function_names=["get_database_schema"],
                )
            ),
            temperature=0.1,
            max_output_tokens=4096,
        ),
    )

    schema_calls = schema_response.function_calls or []

    if not schema_calls or schema_calls[0].name != "get_database_schema":
        raise RuntimeError("LLM did not call get_database_schema first.")

    model_content = get_candidate_content(schema_response)
    if model_content is not None:
        working_history.append(model_content)

    schema_call = schema_calls[0]
    schema_result = run_tool_and_display("get_database_schema", {})

    schema_response_part = types.Part.from_function_response(
        name=schema_call.name,
        response={"result": schema_result},
    )
    working_history.append(types.Content(role="user", parts=[schema_response_part]))

    for tool_round in range(MAX_TOOL_TRIES):

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=working_history,
            config=types.GenerateContentConfig(
                system_instruction=LLM_INSTRUCTIONS,
                tools=all_tools,
                temperature=0.1,
                max_output_tokens=4096,
            ),
        )

        function_calls = response.function_calls or []

        if not function_calls:
            answer = (response.text or "Gemini returned an empty response.").strip()
            model_content = get_candidate_content(response)
            if model_content is not None:
                working_history.append(model_content)

            chat_history.append(user_content)
            chat_history.append(
                types.Content(
                    role="model",
                    parts=[types.Part.from_text(text=answer)],
                )
            )
            del chat_history[:-12]
            return answer

        model_content = get_candidate_content(response)
        if model_content is not None:
            working_history.append(model_content)

        function_response_parts = []
        for function_call in function_calls:
            tool_name = function_call.name
            tool_arguments = function_call.args or {}
            tool_result = run_tool_and_display(tool_name, tool_arguments)

            function_response_parts.append(
                types.Part.from_function_response(
                    name=tool_name,
                    response={"result": tool_result},
                )
            )

        working_history.append(
            types.Content(role="user", parts=function_response_parts)
        )

    # Final fallback: disable tool calls explicitly while keeping tools declared.
    final_response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=working_history,
        config=types.GenerateContentConfig(
            system_instruction=LLM_INSTRUCTIONS,
            tools=all_tools,
            tool_config=types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(mode="NONE")
            ),
            temperature=0.1,
            max_output_tokens=4096,
        ),
    )
    answer = (final_response.text or "Gemini could not produce a final answer.").strip()

    chat_history.append(user_content)
    chat_history.append(
        types.Content(role="model", parts=[types.Part.from_text(text=answer)])
    )
    del chat_history[:-12]

    return answer


# =============== Main Application Starting Point / Home Screen and Question Prompt ======================

# Main terminal and starting screen for the program.
def print_welcome_screen():

    print("=" * 81)
    print("                        OURAIRPORTS LLM ENHANCED DATABASE")
    print("=" * 81)
    print("Ask questions about the OurAirports PostgreSQL database.")
    print("This application uses Google Gemini to help query the database.")
    print("Responses are capped to a certain length as to not overflow the LLM's context.")
    print("\nCommands: /help  /reset  /exit")
    print("Generated SELECT SQL queries will be displayed.")
    print("-" * 81)

# Set up the Gemini client and keep accepting questions through the terminal.
def main():

    # Check for API key.
    if not GEMINI_API_KEY:
        
        print("ERROR: GEMINI_API_KEY is missing from your .env file.")
        return
        
    # Check for database password.
    if not DATABASE_PASSWORD:
        
        print("ERROR: DATABASE_PASSWORD is missing from your .env file.")
        return

    try:
        
        client = genai.Client(api_key=GEMINI_API_KEY)
        
    except Exception as error:
        
        print("Could not initialize Gemini LLM: {}".format(error))
        return

    # Test the database connection before displaying the chat prompt.
    try:
        
        connection = connect_to_database()
        connection.close()
        
    except Exception as error:
        
        print("Could not connect to postgresql: {}".format(error))
        client.close()
        return

    # Display Basic information and home screen.
    chat_history = []
    print_welcome_screen()
    print("Connected to PostgreSQL database: {}".format(DATABASE_NAME))
    print("Gemini model: {}\n".format(GEMINI_MODEL))

    try:
        
        while True:
            
            # Get user question input.
            user_question = input("User: ").strip()

            if not user_question:
                
                continue
                
            # Check for and handle specific commands.
            
            if user_question.lower() == "/exit":
                
                print("Goodbye.")
                break
                
            if user_question.lower() == "/help":
                
                print("Ask a question about airports, countries, regions, runways, ")
                print("frequencies, or navigation aids. Use /reset to clear chat history.")
                continue
                
            if user_question.lower() == "/reset":
                
                chat_history.clear()
                print("Conversation history cleared.\n")
                continue

            # Handle the Gemini LLM's response.
            try:
                
                answer = ask_gemini(client, user_question, chat_history)
                print("\nGEMINI RESPONSE")
                print("=" * 81)
                print(answer)
                print("=" * 81 + "\n")
                
            except Exception as error:
                
                print("\nAn error occurred: {}\n".format(error))

    except (KeyboardInterrupt, EOFError):
        
        print("\nGoodbye.")
        
    finally:
        
        client.close()


# Start the terminal application when this file is run directly.
if __name__ == "__main__":
    main()
