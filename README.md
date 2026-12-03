======================================================================================================================
Python Based Command Line Interface for communicating with a Google Gemini LLM to run queries on a PostgreSQL database
======================================================================================================================

This program uses a modfied version of the OurAirports database and the offical datasets from OurAirports.
All datasets are included as .csv files and the setup batch script will create PostgreSQL users and the
database automatically.  The program requires python 3.11, psycopg2, dotenv, and google-genai.

Instructions:

If not already installed, install PostgreSQL 18 and start the service using port 5432.
If not already installed, install python 3.11 with pip and PATH variable set, then run the following commands in cmd:

    pip install psycopg2
    pip install dotenv
    python -m pip install --upgrade google-genai

Next, edit the .env file and paste your Google AI Studio API key, then save it and run setup.bat as administrator.
If the database and users were created sucessfully, run main.py as administrator.

To interact with the database, ask questions in natural language, and the LLM will query the database and respond.
If the LLM's response does not give a formatted table, try asking the question again.
If an error occurs that describes the model being in high demand, the model can be changed in the .env file.