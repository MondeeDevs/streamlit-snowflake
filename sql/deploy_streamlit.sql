-- Deploy Streamlit in Snowflake untuk aplikasi Integrasi API Eksternal.
--
-- Ganti placeholder berikut sebelum dijalankan:
-- <DATABASE_NAME>   database target
-- <SCHEMA_NAME>     schema target
-- <WAREHOUSE_NAME>  warehouse untuk menjalankan Streamlit
-- <APP_OWNER_ROLE>  role yang akan membuat/menjalankan app
--
-- Upload file app/streamlit_app.py ke:
-- @streamlit_external_api_stage/app/streamlit_app.py
--
-- Jika memakai SnowSQL:
-- PUT file://app/streamlit_app.py @streamlit_external_api_stage/app/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

USE ROLE ACCOUNTADMIN;
USE DATABASE <DATABASE_NAME>;
USE SCHEMA <SCHEMA_NAME>;

CREATE OR REPLACE NETWORK RULE external_public_api_rule
  TYPE = HOST_PORT
  VALUE_LIST = (
    'geocoding-api.open-meteo.com:443',
    'api.open-meteo.com:443',
    'www.themealdb.com:443'
  )
  MODE = EGRESS;

CREATE OR REPLACE EXTERNAL ACCESS INTEGRATION external_public_api_integration
  ALLOWED_NETWORK_RULES = (external_public_api_rule)
  ENABLED = TRUE;

GRANT USAGE ON INTEGRATION external_public_api_integration TO ROLE <APP_OWNER_ROLE>;
GRANT USAGE ON WAREHOUSE <WAREHOUSE_NAME> TO ROLE <APP_OWNER_ROLE>;
GRANT USAGE ON DATABASE <DATABASE_NAME> TO ROLE <APP_OWNER_ROLE>;
GRANT USAGE ON SCHEMA <DATABASE_NAME>.<SCHEMA_NAME> TO ROLE <APP_OWNER_ROLE>;

USE ROLE <APP_OWNER_ROLE>;
USE DATABASE <DATABASE_NAME>;
USE SCHEMA <SCHEMA_NAME>;

CREATE OR REPLACE STAGE streamlit_external_api_stage
  DIRECTORY = (ENABLE = TRUE);

-- Upload streamlit_app.py ke stage sebelum menjalankan CREATE STREAMLIT.

CREATE OR REPLACE STREAMLIT external_api_app
  FROM @streamlit_external_api_stage/app/
  MAIN_FILE = 'streamlit_app.py'
  QUERY_WAREHOUSE = <WAREHOUSE_NAME>
  TITLE = 'Integrasi API Eksternal'
  EXTERNAL_ACCESS_INTEGRATIONS = (external_public_api_integration);

DESCRIBE STREAMLIT external_api_app;
