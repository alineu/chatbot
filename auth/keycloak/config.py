import os

KEYCLOAK_SERVER_URL = os.getenv("KEYCLOAK_SERVER_URL")
KEYCLOAK_REALM      = os.getenv("KEYCLOAK_REALM")
KEYCLOAK_CLIENT_ID  = os.getenv("KEYCLOAK_CLIENT_ID")
KEYCLOAK_VERIFY     = os.getenv("KEYCLOAK_VERIFY") == 'True' # Change to False if you don't have SSL