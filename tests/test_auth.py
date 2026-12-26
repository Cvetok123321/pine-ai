import hashlib, hmac, time
from urllib.parse import urlencode
from app.auth import verify_init_data

def sign(d, t="1:test"):
    s = hmac.new(b"WebAppData", t.encode(), hashlib.sha256).digest()
    c = "\n".join(f"{k}={v}" for k, v in sorted(d.items()))
    return urlencode({**d, "hash": hmac.new(s, c.encode(), hashlib.sha256).hexdigest()})

def test_auth():
    ok = {"auth_date": str(int(time.time())), "user": '{"id":1}'}
    assert verify_init_data(sign(ok), "1:test") == {"id": 1}
    assert verify_init_data(sign(ok), "2:other") is None
    assert verify_init_data(sign({**ok, "auth_date": "1"}), "1:test") is None
