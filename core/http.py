"""Small JSON transport. Never forward authorization on redirects or log payloads."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .model import Failure, HPMError, require


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request(url, headers, payload=None, method="GET"):
    data = json.dumps(payload).encode() if payload is not None else None
    req = Request(url, data, {"Content-Type": "application/json", **headers}, method=method)
    try:
        with build_opener(NoRedirect).open(req, timeout=20) as response:
            result = json.load(response)
            require(isinstance(result, dict), "Expected JSON object", Failure.UNAVAILABLE)
            return result
    except HTTPError as error:
        kind = {401: Failure.FORBIDDEN, 403: Failure.FORBIDDEN, 404: Failure.NOT_FOUND,
                409: Failure.CONFLICT, 422: Failure.CONFLICT}.get(error.code, Failure.UNAVAILABLE)
        raise HPMError(kind, f"Provider HTTP {error.code}. Verify access and rediscover before retrying") from None
    except (URLError, OSError, ValueError):
        raise HPMError(Failure.UNAVAILABLE, "Uncertain provider response. Rediscover before retrying") from None
