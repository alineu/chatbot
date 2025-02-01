# from functools import wraps
# from flask import request, jsonify
# from keycloak import KeycloakOpenID, KeycloakAuthenticationError, KeycloakConnectionError
# import logging
# import auth.keycloak.config as config

# log = logging.getLogger('keycloak')

# # Initialize Keycloak client
# keycloak_openid = KeycloakOpenID(
#     server_url=config.KEYCLOAK_SERVER_URL,
#     client_id=config.KEYCLOAK_CLIENT_ID,
#     realm_name=config.KEYCLOAK_REALM,
#     verify=config.KEYCLOAK_VERIFY
# )

# def validate_auth_token(required_roles= None):
#     def decorator(f):
#         @wraps(f)
#         def decorated_function(*args, **kwargs):
#             auth_header = request.headers.get('Authorization')
#             if not auth_header:
#                 log.warning("Authorization Bearer header is missing.")
#                 return jsonify({'description': 'Authorization Bearer header is missing.'}), 401
#             try:
#                 # Get token from the Authorization header
#                 token = auth_header.split()[1]
                
#                 # Validate the token with Keycloak
#                 userinfo = keycloak_openid.userinfo(token)
#                 token_details = keycloak_openid.decode_token(token)
                
#                 user_id = userinfo.get('preferred_username', '')
#                 if not user_id:
#                     return jsonify({"description": 'Authorization Bearer Token is Invalid.'}), 401
                
#                 # Get user data
#                 kwargs['current_user'] = userinfo
                
#                 # Validate roles if required
#                 # Returns 403 if at least one of the required roles is not present in the user's roles
#                 if required_roles:
#                     if 'realm_access' not in token_details or 'roles' not in token_details['realm_access']:
#                         return jsonify({'description': 'User role not authorized.'}), 403
#                     user_roles = token_details['realm_access']['roles']
#                     if not set( required_roles ) & set( user_roles ):
#                         return jsonify({'description': 'User role not authorized.'}), 403
                
#             except KeycloakAuthenticationError as error:
#                 log.error(f"Authentication Error: {error}")
#                 return jsonify({'description': 'Authorization Bearer Token is Invalid.'}), 401
#             except KeycloakConnectionError as error:
#                 log.error(f"Could not connect to Keycloak server. {error}")
#                 return jsonify({'description': 'Cannot connect to authentication server.'}), 403
#             except Exception as error:
#                 log.error(f"Exception: {error}")
#                 return jsonify({'description': str(error)}), 500
#             return f(*args, **kwargs)
#         return decorated_function
#     return decorator

from functools import wraps
from flask import request, jsonify, g
from keycloak import KeycloakOpenID, KeycloakAuthenticationError, KeycloakConnectionError
import logging
import auth.keycloak.config as config

log = logging.getLogger('keycloak')

# Initialize Keycloak client
keycloak_openid = KeycloakOpenID(
    server_url=config.KEYCLOAK_SERVER_URL,
    client_id=config.KEYCLOAK_CLIENT_ID,
    realm_name=config.KEYCLOAK_REALM,
    verify=config.KEYCLOAK_VERIFY
)

def validate_auth_token(required_roles=None):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            auth_header = request.headers.get('Authorization')
            if not auth_header:
                log.warning("Authorization Bearer header is missing.")
                return jsonify({'description': 'Authorization Bearer header is missing.'}), 401

            try:
                token = auth_header.split()[1]  # Extract token
                
                # Validate token with Keycloak
                userinfo = keycloak_openid.userinfo(token)
                token_details = keycloak_openid.decode_token(token)
                
                user_id = userinfo.get('preferred_username', '')
                if not user_id:
                    return jsonify({"description": 'Authorization Bearer Token is Invalid.'}), 401

                # Store user info in Flask `g` (global context)
                g.current_user = userinfo

                # Validate roles if required
                if required_roles:
                    if 'realm_access' not in token_details or 'roles' not in token_details['realm_access']:
                        return jsonify({'description': 'User role not authorized.'}), 403
                    
                    user_roles = token_details['realm_access']['roles']
                    if not set(required_roles) & set(user_roles):
                        return jsonify({'description': 'User role not authorized.'}), 403

            except KeycloakAuthenticationError as error:
                log.error(f"Authentication Error: {error}")
                return jsonify({'description': 'Authorization Bearer Token is Invalid.'}), 401
            except KeycloakConnectionError as error:
                log.error(f"Could not connect to Keycloak server. {error}")
                return jsonify({'description': 'Cannot connect to authentication server.'}), 403
            except Exception as error:
                log.error(f"Exception: {error}")
                return jsonify({'description': str(error)}), 500

            return f(*args, **kwargs)  # Call the original function
        return decorated_function
    return decorator
