# Airport Database AI (Python 3.11, no application OOP)

This is a small terminal application that connects Gemini to the existing
`ourairports` PostgreSQL database. The Python application defines functions,
not its own classes.

## What it does

1. Displays a terminal welcome screen and accepts natural-language questions.
2. Calls `get_database_schema()` first for every new question.
3. Makes `search_metadata(keywords)` available after the schema has been read.
4. Makes `execute_sql(query)` available to run one read-only SELECT statement.
5. Shows each tool call, its arguments, and its output in the terminal.
6. Shows the exact SELECT statement and the returned Markdown table.
7. Sends tool results back to Gemini so it can explain the answer in plain English.

The three functions are all in `main.py`. There are no user-defined classes,
agent frameworks, or separate database/agent modules.

## 1. Requirements

- Windows
- Python 3.11
- PostgreSQL 18 running locally (or another reachable PostgreSQL server)
- The existing `ourairports` database and its six tables
- A Google AI Studio API key

## 2. Create a read-only PostgreSQL login

The application should not connect as `postgres` or `airport_admin`. It uses a
separate login named `airport_reader` that has SELECT privileges only.

1. Open `create_readonly_user.sql`.
2. Replace `REPLACE_WITH_A_STRONG_PASSWORD` with a password of your choice.
3. Save the file.
4. Open Command Prompt and run:

```bat
psql -X -v ON_ERROR_STOP=1 -U postgres -d postgres -f "C:\project_sql\airport_database_ai_no_oop\create_readonly_user.sql"
```

Change the path to match where you extracted this project. The script grants
read access to the existing tables in `public` and to future tables created by
`airport_admin`. It is intended to be run once. If `airport_reader` already
exists, it updates its password and grants.

## 3. Install the Python packages

Open Command Prompt and navigate to the project folder:

```bat
cd /d C:\project_sql\airport_database_ai_no_oop
py -3.11 --version
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Configure the API key and database connection

Create your environment file:

```bat
copy .env.example .env
notepad .env
```

Set these values:

```ini
GEMINI_API_KEY=your_google_ai_studio_api_key
GEMINI_MODEL=gemini-3.8-flash
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ourairports
DB_USER=airport_reader
DB_PASSWORD=the_password_you_set_in_the_sql_script
DB_SCHEMA=public
```

Save `.env`. Do not share it or upload it to source control; it contains
credentials.

Create an API key in Google AI Studio:
https://aistudio.google.com/app/apikey

## 5. Run the program

Make sure PostgreSQL is running, then execute:

```bat
python main.py
```

Commands inside the program:

- `/help` displays help.
- `/reset` clears the short conversation history.
- `/exit` closes the program.

Example questions:

- How many airports are in the United States?
- Find airports in the Phoenix area.
- Which airports have runways longer than 10,000 feet?
- Show the radio frequencies for Phoenix Sky Harbor.
- What tables and relationships are in the database?

## 6. How the schema-first tool workflow is enforced

For each question, the first Gemini request contains only the
`get_database_schema` declaration. It uses function-calling mode `ANY`, so the
model must request that function before the program exposes the other two
functions. Once the schema has been returned, the application makes
`search_metadata` and `execute_sql` available.

The SDK's manual function-calling workflow is used so the program can display
and validate each function call before executing it. The code then sends each
tool result back to Gemini.

## 7. SQL safety and limits

- The PostgreSQL login is intended to have SELECT privileges only.
- The application starts each database tool transaction in read-only mode.
- `execute_sql` accepts one SELECT statement, with no CTEs or multiple
  statements. It rejects SELECT INTO and row-locking SELECT clauses.
- Each query has a 15-second statement timeout.
- At most 50 result rows are returned to Gemini.
- Tool output is capped at approximately 10,000 characters.

These restrictions are deliberate for a small coursework/demo application.
They can be expanded later, but the account should remain least-privileged.

## 8. Important notes

- The program assumes the tables are in the `public` schema. Change `DB_SCHEMA`
  in `.env` if your schema is different.
- It assumes the schema from the supplied project: `country`, `region`,
  `airport`, `runway`, `frequency`, and `navaid`.
- This version does not execute CTE queries beginning with `WITH`.
- The terminal prints tool usage and tool results independently of the LLM's
  final prose. Gemini is also instructed to include tools, SQL, and output in
  its final answer, but the terminal log is the reliable audit record.
- Google API usage may incur charges or be subject to free-tier quotas.

## 9. Troubleshooting

**`ModuleNotFoundError`**

Activate the virtual environment and run `pip install -r requirements.txt`.

**Authentication failure from Gemini**

Check `GEMINI_API_KEY` in `.env` and confirm the key is enabled for the Gemini
Developer API.

**PostgreSQL connection failure**

Check that the PostgreSQL service is running, the port is correct, and the
`airport_reader` password in `.env` matches the password set in SQL.

**Permission denied for a table**

Run the grants in `create_readonly_user.sql` as a PostgreSQL superuser.

**Model does not call the schema tool**

The program treats this as an error instead of allowing the model to continue
without schema information. Check the model name and API response details.
