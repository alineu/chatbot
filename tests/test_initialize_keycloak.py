import unittest
from unittest.mock import patch
from flask import Flask, jsonify
from keycloak import KeycloakAuthenticationError, KeycloakConnectionError
from auth.keycloak.initialize import validate_auth_token
import pytest

# Create a mock Flask app for testing
app = Flask(__name__)

@app.route('/protected', methods=['GET'])
@validate_auth_token(required_roles=['APPLICANT'])
def protected_route(current_user=None):
    return ( jsonify({'description': 'Access granted', 'user': current_user}), 200 )

@pytest.mark.filterwarnings("ignore:TestResult has no addDuration method:RuntimeWarning")
class KeycloakTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pass

    def setUp(self):
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    @patch('auth.keycloak.initialize.keycloak_openid')  # Mock Keycloak client
    def test_keycloak_connection_error(self, mock_keycloak_openid):
        # Mock Keycloak behavior
        mock_keycloak_openid.userinfo.side_effect = KeycloakConnectionError("Connection error")

        # Send a request to the protected route
        response = self.client.get('/protected', headers={'Authorization': 'Bearer valid_token'})

        # Assert the response
        self.assertEqual(response.status_code, 403)
        self.assertIn(b'Cannot connect to authentication server.', response.data)

    @patch('auth.keycloak.initialize.keycloak_openid')  # Mock Keycloak client
    def test_unexpected_exception(self, mock_keycloak_openid):
        # Mock Keycloak behavior
        mock_keycloak_openid.userinfo.side_effect = Exception("Unexpected error")

        # Send a request to the protected route
        response = self.client.get('/protected', headers={'Authorization': 'Bearer valid_token'})

        # Assert the response
        self.assertEqual(response.status_code, 500)
        self.assertIn(b'Unexpected error', response.data)

    @patch('auth.keycloak.initialize.keycloak_openid')  # Mock Keycloak client
    def test_protected_route_no_token(self, mock_keycloak_openid):
        # Send a request to the protected route without an authorization header
        response = self.client.get('/protected')

        # Assert the response
        self.assertEqual(response.status_code, 401)
        self.assertIn(b'Authorization Bearer header is missing.', response.data)

    @patch('auth.keycloak.initialize.keycloak_openid')  # Mock Keycloak client
    def test_protected_route_invalid_token(self, mock_keycloak_openid):
        # Mock Keycloak behavior
        mock_keycloak_openid.userinfo.side_effect = KeycloakAuthenticationError("Invalid token")

        # Send a request to the protected route with an invalid token
        response = self.client.get('/protected', headers={'Authorization': 'Bearer invalid_token'})

        # Assert the response
        self.assertEqual(response.status_code, 401)
        self.assertIn(b'Authorization Bearer Token is Invalid.', response.data)

    @patch('auth.keycloak.initialize.keycloak_openid')  # Mock Keycloak client
    def test_protected_route_success(self, mock_keycloak_openid):
        # Mock Keycloak behavior
        mock_keycloak_openid.userinfo.return_value = {'preferred_username': 'testuser'}
        mock_keycloak_openid.decode_token.return_value = {'realm_access': {'roles': ['APPLICANT']}}

        # Send a request to the protected route with a valid token
        response = self.client.get('/protected', headers={'Authorization': 'Bearer valid_token'})

        # Assert the response
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Access granted', response.data)

    @patch('auth.keycloak.initialize.keycloak_openid')  # Mock Keycloak client
    def test_protected_route_not_required_role(self, mock_keycloak_openid):
        # Mock Keycloak behavior
        mock_keycloak_openid.userinfo.return_value = {'preferred_username': 'testuser'}
        mock_keycloak_openid.decode_token.return_value = {'realm_access': {'roles': ['INVALID_ROLE']}}

        # Send a request to the protected route with a valid token
        response = self.client.get('/protected', headers={'Authorization': 'Bearer valid_token'})

        # Assert the response
        self.assertEqual(response.status_code, 403)
        self.assertIn(b'User role not authorized', response.data)

    @patch('auth.keycloak.initialize.keycloak_openid')  # Mock Keycloak client
    def test_protected_route_user_empty(self, mock_keycloak_openid):
        # Mock Keycloak behavior
        mock_keycloak_openid.userinfo.return_value = {}
        mock_keycloak_openid.decode_token.return_value = {'realm_access': {'roles': ['APPLICANT']}}

        # Send a request to the protected route with a valid token
        response = self.client.get('/protected', headers={'Authorization': 'Bearer valid_token'})

        # Assert the response
        self.assertEqual(response.status_code, 401)
        self.assertIn(b'Authorization Bearer Token is Invalid.', response.data)

if __name__ == '__main__':
    unittest.main()