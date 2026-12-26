import hashlib, hmac, json, time
from urllib.parse import parse_qsl
from typing import Optional

def verify_init_data(init_data: str, token: str, max_age=86400) -> Optional[dict]:
    d = dict(parse_qsl(init_data, keep_blank_values=True))
    got = d.pop("hash", "")
    check = "\n".join(f"{k}={v}" for k, v in sorted(d.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    want = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(want.encode(), got.encode()): return None
    if time.time() - int(d.get("auth_date", 0)) > max_age: return None
    return json.loads(d.get("user", "null"))
