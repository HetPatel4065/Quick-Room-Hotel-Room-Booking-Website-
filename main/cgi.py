"""
Compatibility shim for Python 3.13 where the stdlib 'cgi' module was removed.
Only minimal APIs used by Django 3.0 are provided here.
"""

from typing import Dict, Tuple
import html


def parse_header(line: str) -> Tuple[str, Dict[str, str]]:
    """Parse a Content-type like header.

    Returns a tuple of the main content type and a dict of parameters.
    Example: 'text/html; charset=UTF-8' -> ('text/html', {'charset': 'UTF-8'})
    """
    if not line:
        return "", {}
    # Split on semicolons, the first part is the main value
    parts = [p.strip() for p in line.split(";") if p.strip()]
    if not parts:
        return "", {}
    main = parts[0].lower()
    params: Dict[str, str] = {}
    for p in parts[1:]:
        if "=" in p:
            key, val = p.split("=", 1)
            key = key.strip().lower()
            val = val.strip().strip('"')
            params[key] = val
        else:
            # Parameter without explicit value
            params[p.lower()] = ""
    return main, params


def escape(s: str, quote: bool = False) -> str:
    """Backwards-compatible escape function (was in cgi, now map to html)."""
    return html.escape(s, quote=quote)


