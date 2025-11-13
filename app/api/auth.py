# app/api/auth.py

import os
from flask import request

API_KEY = os.getenv("UTREE_API_KEY")

def require_api_key(fn):
    def wrapper(*args, **kwargs):
        key = request.headers.get("X-API-Key")
        if key != API_KEY:
            return {"error": "unauthorized"}, 401
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper
