import time
from collections import defaultdict, deque
hits = defaultdict(deque)

def allow(uid: int, n=20, per=60) -> bool:
    q, now = hits[uid], time.monotonic()
    while q and now - q[0] > per: q.popleft()
    if len(q) >= n: return False
    q.append(now); return True
