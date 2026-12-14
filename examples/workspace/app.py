"""Fictional workspace service for loopback tests only. No external dependencies."""
import json
from wsgiref.simple_server import make_server


def create_workspace(data, store):
    name = data.get("name") if isinstance(data, dict) else None
    if not isinstance(name, str) or not name.strip():
        return 400, {"error": "name required"}
    name = name.strip()
    key = name.casefold()
    if key in store:
        return 409, {"error": "duplicate"}
    store[key] = name
    return 201, {"name": name}


def make_app():
    store = {}

    def application(env, respond):
        status, payload = 404, {"error": "unknown route"}
        if env["PATH_INFO"] == "/workspaces":
            if env["REQUEST_METHOD"] == "GET":
                status, payload = 200, list(store.values())
            elif env["REQUEST_METHOD"] == "POST":
                size = int(env.get("CONTENT_LENGTH") or 0)
                try:
                    data = json.loads(env["wsgi.input"].read(size))
                    status, payload = create_workspace(data, store)
                except (ValueError, UnicodeError):
                    status, payload = 400, {"error": "invalid JSON"}
            else:
                status, payload = 405, {"error": "method not supported"}
        reason = {200:"OK", 201:"Created", 400:"Bad Request", 404:"Not Found",
                  405:"Method Not Allowed", 409:"Conflict"}[status]
        respond(f"{status} {reason}", [("Content-Type", "application/json")])
        return [json.dumps(payload).encode()]

    return application


def local_server():
    return make_server("127.0.0.1", 0, make_app())
