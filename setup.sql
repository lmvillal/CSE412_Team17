
\set ON_ERROR_STOP on

-- Create the database owner role if it does not exist
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'ourairports_admin') THEN
        CREATE ROLE ourairports_admin LOGIN;
    ELSE
        ALTER ROLE ourairports_admin LOGIN;
    END IF;

    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'ourairports_reader') THEN
        CREATE ROLE ourairports_reader LOGIN;
    ELSE
        ALTER ROLE ourairports_reader LOGIN;
    END IF;
END
$$;

\password ourairports_admin
\password ourairports_reader

-- CREATE DATABASE cannot run inside a transaction or a DO block. The psql
-- \gexec command executes the CREATE DATABASE statement returned by this query.
SELECT 'CREATE DATABASE ourairports OWNER ourairports_admin'
WHERE NOT EXISTS (
    SELECT 1 FROM pg_database WHERE datname = 'ourairports'
)\gexec

-- Keep the correct owner and grant the two roles database access.
ALTER DATABASE ourairports OWNER TO ourairports_admin;
GRANT CONNECT, TEMPORARY ON DATABASE ourairports TO ourairports_admin;
GRANT CONNECT ON DATABASE ourairports TO ourairports_reader;

\connect ourairports

-- Allow the reader to access objects in public.
GRANT USAGE ON SCHEMA public TO ourairports_reader;
ALTER DEFAULT PRIVILEGES FOR ROLE ourairports_admin IN SCHEMA public
    GRANT SELECT ON TABLES TO ourairports_reader;

SET ROLE ourairports_admin;

-- Create Tables from schema.sql
\i sql/schema.sql

-- Fill table data with the .csv file data
\i sql/fill_data_with_copy.sql

-- Return to the postgres role so it can apply the final reader grants.
RESET ROLE;

-- Grant SELECT on all six tables that were just created.
GRANT USAGE ON SCHEMA public TO ourairports_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO ourairports_reader;

-- Make read-only the default for every connection made by ourairports_reader
ALTER ROLE ourairports_reader IN DATABASE ourairports
    SET default_transaction_read_only = on;

\echo
\echo ================================================================
\echo DATABASE SETUP FINISHED
\echo Database: ourairports
\echo Owner: ourairports_admin
\echo Application login: ourairports_reader (read-only)
\echo Tables created and CSV files imported.
\echo ================================================================
