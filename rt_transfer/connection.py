"""Review Tool account, HTTP calls, and small file helpers.

grequests patches ssl on import. Patch before requests is imported, otherwise
HTTPS calls recurse inside SSLContext.verify_mode.
"""
import os
import time
from pathlib import Path

from gevent import monkey as _gevent_monkey

_gevent_monkey.patch_all(thread=False, select=False)

import requests
import yaml

DEFAULT_BASE_URL = "https://reviewtool.homeip.net/ReviewTool"


def connection():
    """Return (base_url, username, password) from the environment.

    RT_USERNAME and RT_PASSWORD are required.
    RT_BASE_URL defaults to https://reviewtool.homeip.net/ReviewTool.
    """
    base_url = os.environ.get("RT_BASE_URL", DEFAULT_BASE_URL).strip().rstrip("/")
    username = os.environ.get("RT_USERNAME", "").strip()
    password = os.environ.get("RT_PASSWORD", "")
    if not username or password == "":
        raise RuntimeError("Set RT_USERNAME and RT_PASSWORD. RT_BASE_URL is optional.")
    return base_url, username, password


def looks_like_csv(text):
    sample = text.lstrip("\ufeff \t\r\n")
    if len(sample) < 16 or sample.startswith("<"):
        return False
    header = sample.splitlines()[0]
    return "," in header


def post_form(action, fields, max_attempts=3):
    """POST a Review Tool form and return the CSV body."""
    base_url, username, password = connection()
    url = "{}/Review/{}".format(base_url, action)
    data = dict(fields)
    data["username"] = username
    data["password"] = password

    last_error = "no response"
    for attempt in range(1, max_attempts + 1):
        try:
            response = requests.post(url, data=data)
            text = response.text
            if response.status_code == 200 and looks_like_csv(text):
                return text
            last_error = "HTTP {}, {} bytes, body {!r}".format(
                response.status_code, len(text), text[:120]
            )
        except Exception as exc:
            last_error = str(exc)
        print("{} attempt {}/{}: {}".format(action, attempt, max_attempts, last_error))

    raise RuntimeError("{} failed after {} attempts: {}".format(action, max_attempts, last_error))


def load_yaml(path):
    with open(path, "r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError("Config must be a mapping: {}".format(path))
    return data


def cache_is_fresh(path, cache_minutes):
    if cache_minutes <= 0 or not path.is_file() or path.stat().st_size == 0:
        return False
    age_minutes = (time.time() - path.stat().st_mtime) / 60.0
    return age_minutes < cache_minutes


def write_atomic(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(str(path) + ".part")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)
