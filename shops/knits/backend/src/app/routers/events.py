"""
Anonymous visitor analytics from the shop and landing frontends.

Each event is printed as one JSON line, so it lands in this Lambda's CloudWatch log group
and can be queried with Logs Insights, e.g.:

    fields @timestamp, app, type, path
    | filter log = "web_event"
    | sort @timestamp asc

The frontends send text/plain (so browsers skip the CORS preflight and sendBeacon works),
so the body is parsed by hand rather than by a Pydantic model.
"""
import json

from fastapi import APIRouter, Request, Response

router = APIRouter()

APPS = {"knits", "jewelry", "landing"}
MAX_BODY_BYTES = 64 * 1024
MAX_EVENTS = 100
MAX_STR = 1000
RESERVED = {"log", "app", "sid", "vid", "ua"}


def _clean(value, depth=0):
    """Bound the size and shape of anything a browser sends us."""
    if value is None or isinstance(value, (bool, int, float)):
        return value
    if isinstance(value, str):
        return value[:MAX_STR]
    if depth >= 3:
        return str(value)[:MAX_STR]
    if isinstance(value, list):
        return [_clean(v, depth + 1) for v in value[:30]]
    if isinstance(value, dict):
        return {str(k)[:40]: _clean(v, depth + 1) for k, v in list(value.items())[:40]}
    return str(value)[:MAX_STR]


@router.post("")
async def collect_events(request: Request):
    body = await request.body()
    if len(body) > MAX_BODY_BYTES:
        return Response(status_code=413)
    try:
        data = json.loads(body)
        events = data["events"]
        if not isinstance(events, list):
            raise ValueError("events must be a list")
    except (ValueError, KeyError, TypeError):
        return Response(status_code=400)

    base = {
        "log": "web_event",
        "app": data.get("app") if data.get("app") in APPS else "unknown",
        "sid": _clean(data.get("sid")),
        "vid": _clean(data.get("vid")),
        "ua": request.headers.get("user-agent", "")[:300],
    }
    for event in events[:MAX_EVENTS]:
        if isinstance(event, dict):
            fields = {k: v for k, v in _clean(event).items() if k not in RESERVED}
            print(json.dumps({**base, **fields}, ensure_ascii=False, separators=(",", ":")))
    return Response(status_code=204)
