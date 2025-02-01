export KEYCLOAK_URL="https://rapid-cc2-keycloak.inadevus.com/auth/"
export CLIENT_ID="rapid-ui-development"
export USERNAME="johndoe10"
export PASSWORD="Password123"

ACCESS_TOKEN=$(curl -X POST "$KEYCLOAK_URL" \
     -d "client_id=$CLIENT_ID" \
     -d "grant_type=password" \
     -d "username=$USERNAME" \
     -d "password=$PASSWORD" | jq -r '.access_token')

echo "Your Token: $ACCESS_TOKEN"
https://rapid-cc2-keycloak.inadevus.com/auth/realms/ceebit/protocol/openid-connect/token