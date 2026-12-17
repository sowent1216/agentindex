"""Python 3.10+. Use only trusted, fixed, free public GET endpoints."""
import json
import re
import time
from datetime import datetime, timezone
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.error import HTTPError
from urllib.parse import urlsplit
from http.client import HTTPException


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def retry_delay(status, header, now=None):
    if status not in (429, 502, 503, 504):
        return None
    if header is None:
        return None if status == 429 else 1
    value = header.strip()
    if re.fullmatch(r'[0-9]+', value):
        delay = float(value)
    elif re.fullmatch(r'[A-Z][a-z]{2}, [0-9]{2} [A-Z][a-z]{2} [0-9]{4} [0-9:]{8} GMT', value):
        try:
            dt = datetime.strptime(value, '%a, %d %b %Y %H:%M:%S GMT')
            delay = dt.replace(tzinfo=timezone.utc).timestamp() - (time.time() if now is None else now)
        except (ValueError, OverflowError, OSError):
            return None
    else:
        return None
    return max(1, delay) if delay <= 5 else None


def read_json(url, *, free_to_repeat=False, validate=lambda x: True):
    u = urlsplit(url)
    if u.scheme != 'https' or not u.hostname or u.username is not None or u.fragment:
        raise ValueError('Public HTTPS URL required')
    client = build_opener(_NoRedirect)
    codes = []
    for i in range(2):
        try:
            req = Request(url, headers={'Accept': 'application/json'}, method='GET')
            with client.open(req, timeout=4.5) as r:
                codes.append(r.status)
                try:
                    data = json.load(r)
                except ValueError:
                    return dict(ok=False, codes=codes, reason='invalid_json')
        except HTTPError as e:
            codes.append(e.code)
            after = e.headers.get('Retry-After')
            e.close()
            delay = retry_delay(e.code, after)
            if i or free_to_repeat is not True or delay is None:
                return dict(ok=False, codes=codes, reason='http', after=after)
            time.sleep(delay)
            continue
        except (OSError, HTTPException):
            return dict(ok=False, codes=(codes+[None])[:i+1], reason='network')
        if validate(data) is not True:
            return dict(ok=False, codes=codes, reason='invalid_data')
        return dict(ok=True, codes=codes, data=data)
