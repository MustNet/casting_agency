# auth.py
import json
import os
from functools import wraps
from urllib.request import urlopen

from jose import jwt
from flask import request, abort, g, jsonify

AUTH0_DOMAIN = os.environ.get("AUTH0_DOMAIN")
ALGORITHMS = ["RS256"]
API_AUDIENCE = os.environ.get("AUTH0_AUDIENCE")


class AuthError(Exception):
    def __init__(self, error, status_code):
        super().__init__(error)
        self.error = error
        self.status_code = status_code


def get_token_auth_header():
    """Holt das Bearer Token aus dem Authorization Header."""
    auth = request.headers.get("Authorization", None)
    if not auth:
        raise AuthError({"code": "authorization_header_missing",
                         "description": "Authorization header is expected"}, 401)

    parts = auth.split()

    if parts[0].lower() != "bearer":
        raise AuthError({"code": "invalid_header",
                         "description": "Authorization header must start with Bearer"}, 401)
    elif len(parts) == 1:
        raise AuthError({"code": "invalid_header",
                         "description": "Token not found"}, 401)
    elif len(parts) > 2:
        raise AuthError({"code": "invalid_header",
                         "description": "Authorization header must be Bearer token"}, 401)

    token = parts[1]
    return token


def check_permissions(permission, payload):
    """Prüft, ob das permission im Token payload vorhanden ist."""
    if "permissions" not in payload:
        raise AuthError({"code": "invalid_claims",
                         "description": "Permissions not included in JWT."}, 403)
    if permission not in payload["permissions"]:
        raise AuthError({"code": "unauthorized",
                         "description": "Permission not found."}, 403)
    return True


def verify_decode_jwt(token):
    """Validiert das JWT mithilfe des JWKS-Endpunkts von Auth0."""
    if not AUTH0_DOMAIN or not API_AUDIENCE:
        raise Exception("AUTH0_DOMAIN und AUTH0_AUDIENCE müssen als Umgebungsvariablen gesetzt sein.")

    jsonurl = urlopen(f"https://{AUTH0_DOMAIN}/.well-known/jwks.json")
    jwks = json.loads(jsonurl.read())

    unverified_header = jwt.get_unverified_header(token)
    kid = unverified_header.get("kid")
    if not kid:
        raise AuthError({"code": "invalid_header",
                         "description": "Authorization malformed."}, 401)

    rsa_key = {}
    for key in jwks["keys"]:
        if key["kid"] == kid:
            rsa_key = {
                "kty": key["kty"],
                "kid": key["kid"],
                "use": key["use"],
                "n": key["n"],
                "e": key["e"]
            }

    if not rsa_key:
        raise AuthError({"code": "invalid_header",
                         "description": "Unable to find the appropriate key"}, 401)

    try:
        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=ALGORITHMS,
            audience=API_AUDIENCE,
            issuer=f"https://{AUTH0_DOMAIN}/"
        )
        return payload

    except jwt.ExpiredSignatureError:
        raise AuthError({"code": "token_expired",
                         "description": "Token expired."}, 401)

    except jwt.JWTClaimsError:
        raise AuthError({"code": "invalid_claims",
                         "description": "Incorrect claims. Check the audience and issuer."}, 401)

    except Exception:
        raise AuthError({"code": "invalid_header",
                         "description": "Unable to parse authentication token."}, 400)


def requires_auth(permission=""):
    """Dekorator, um Endpoints gegen ein Permission-Claim zu schützen.
    Wandelt auch beliebige Exceptions aus check_permissions in AuthError um,
    damit Tests, die check_permissions mocken (z.B. side_effect=Exception('forbidden')),
    ein sauberes AuthError/403 erzeugen."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            token = get_token_auth_header()
            payload = verify_decode_jwt(token)
            try:
                check_permissions(permission, payload)
            except AuthError:
                # bereits korrekte AuthError - einfach weiterwerfen
                raise
            except Exception as e:
                # allgemeine Exception (z.B. Test-Mock) in AuthError übersetzen
                raise AuthError({"code": "unauthorized",
                                 "description": str(e)}, 403)
            # Payload für Handler verfügbar machen
            g.current_user = payload
            # Falls der Endpunkt so implementiert ist, dass er das payload als erstes Argument erwartet:
            # rufe f mit payload an, wenn f erwartet, dass payload übergeben wird.
            try:
                # Versuche, das payload als erstes Argument zu geben (falls der Handler es erwartet).
                return f(payload, *args, **kwargs)
            except TypeError:
                # Wenn der Handler kein payload-Argument erwartet, rufe ohne payload auf.
                return f(*args, **kwargs)
        return wrapper
    return decorator
