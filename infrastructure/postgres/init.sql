-- Initialize extensions and service-owned schemas.
-- Business tables are created by each service's migrations in later phases.

CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS assistant;
CREATE SCHEMA IF NOT EXISTS google;
CREATE SCHEMA IF NOT EXISTS memory;
CREATE SCHEMA IF NOT EXISTS automation;

COMMENT ON SCHEMA assistant IS 'Owned by Assistant Service';
COMMENT ON SCHEMA google IS 'Owned by Google Service';
COMMENT ON SCHEMA memory IS 'Owned by Memory Service';
COMMENT ON SCHEMA automation IS 'Owned by Automation Service';
