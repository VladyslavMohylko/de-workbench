-- Creates the three empty schemas (think "folders for tables") of the workbench.
-- Postgres runs this file by itself the very first time it starts.
-- "make init-postgres" runs it again; that is always safe, nothing is overwritten.
--
-- The user that runs this file (POSTGRES_USER in .env) owns the schemas, so it can
-- create, change and delete anything inside them.

CREATE SCHEMA IF NOT EXISTS ods;  -- raw data, stored exactly as it arrived from the API
CREATE SCHEMA IF NOT EXISTS tdm;  -- cleaned data, split into many small related tables
CREATE SCHEMA IF NOT EXISTS dwh;  -- data reshaped for reports and business questions
