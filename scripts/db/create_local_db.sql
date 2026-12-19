-- Creates the VibeGalaxy local role and database (AGENTS.md rule 1, D-068).
-- Touches nothing else on the server. Safe to run twice.
-- Run through scripts/db/create_local_db.ps1, which passes the password as :pw.
\set ON_ERROR_STOP on

SELECT format('CREATE ROLE vibegalaxy LOGIN CREATEDB PASSWORD %L', :'pw')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'vibegalaxy') \gexec

SELECT format('ALTER ROLE vibegalaxy PASSWORD %L', :'pw')
WHERE EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'vibegalaxy') \gexec

SELECT 'CREATE DATABASE vibegalaxy_dev OWNER vibegalaxy ENCODING ''UTF8'' TEMPLATE template0'
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = 'vibegalaxy_dev') \gexec

\echo 'OK: role vibegalaxy and database vibegalaxy_dev are ready.'
