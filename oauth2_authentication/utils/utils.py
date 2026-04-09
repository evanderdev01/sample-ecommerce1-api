import base64


def extract_basic_auth_credentials(authorization_header):
    # Extract credentials from the Authorization header
    encoded_credentials = authorization_header.split(' ')[1]
    decoded_credentials = base64.b64decode(encoded_credentials).decode('utf-8')
    username, _ = decoded_credentials.split(':')
    return username
