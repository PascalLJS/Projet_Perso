import asyncio, ipaddress, os, sys, time
from collections import defaultdict, deque

BASE        = os.path.dirname(os.path.abspath(__file__))
PORT_BASE   = int(os.environ.get("BADSEED_PORT_BASE", "1337"))
BIND        = os.environ.get("BADSEED_BIND", "0.0.0.0")
LEVEL_COUNT = 5
LEVELS      = {PORT_BASE + i: os.path.join(BASE, "levels", f"level{i+1}.py")
               for i in range(LEVEL_COUNT)}

MAX_LEN, TIMEOUT, MAX_CONC, MAX_PER_IP = 256, 5, 20, 5

# --- brute force mitigation (counted per client, across ALL levels) -----------
FAIL_LIMIT  = int(os.environ.get("BADSEED_FAIL_LIMIT", "10"))   # answers allowed...
FAIL_WINDOW = int(os.environ.get("BADSEED_FAIL_WINDOW", "60"))  # ...within this many seconds
LOCKOUT     = int(os.environ.get("BADSEED_LOCKOUT", "120"))     # first lock, in seconds
MAX_LOCK    = 3600                                              # locks double each time, up to this
REQ_LIMIT   = 30                                                # any requests allowed...
REQ_WINDOW  = 10                                                # ...within this many seconds

per_ip       = defaultdict(int)       # open connections
attempts     = defaultdict(deque)     # timestamps of submitted answers
reqs         = defaultdict(deque)     # timestamps of requests
strikes      = defaultdict(int)       # how many times this client was locked
locked_until = {}                     # client -> time the lock ends

def client_key(ip):
    """IPv4: the address. IPv6: the whole /64, since one user owns 2**64 addresses."""
    try:
        addr = ipaddress.ip_address(ip)
        if addr.version == 6:
            if addr.ipv4_mapped:
                return str(addr.ipv4_mapped)
            return str(ipaddress.ip_network(f"{addr}/64", strict=False))
        return str(addr)
    except ValueError:
        return ip

def prune(q, window, now):
    while q and now - q[0] > window:
        q.popleft()

def locked_for(key, now):
    """Seconds left on the lock for this client (0 if not locked)."""
    until = locked_until.get(key, 0)
    if until > now:
        return int(until - now) + 1
    locked_until.pop(key, None)
    return 0

def too_many_requests(key, now):
    q = reqs[key]
    prune(q, REQ_WINDOW, now)
    q.append(now)
    return len(q) > REQ_LIMIT

def lock(key, now):
    strikes[key] += 1
    secs = min(LOCKOUT * 2 ** (strikes[key] - 1), MAX_LOCK)
    locked_until[key] = now + secs
    attempts[key].clear()
    return secs

def charge_attempt(key, now):
    """Count a submitted answer BEFORE running it, so parallel requests
    cannot slip past the limit. Returns the lock time if refused, else 0."""
    q = attempts[key]
    prune(q, FAIL_WINDOW, now)
    if len(q) >= FAIL_LIMIT:
        return lock(key, now)
    q.append(now)
    return 0

def make_handler(script):
    sem = asyncio.Semaphore(MAX_CONC)

    async def refuse(writer, secs):
        writer.write(f"too many attempts, wait {secs}s\n".encode())
        try: await writer.drain()
        except Exception: pass

    async def handle(reader, writer):
        key = client_key(writer.get_extra_info("peername")[0])
        now = time.monotonic()

        # 1. blocked or flooding? answer cheaply, run nothing
        wait = locked_for(key, now)
        if wait or too_many_requests(key, now):
            try:                                # drain the player's line so the reply isn't lost
                await asyncio.wait_for(reader.readline(), timeout=1)
            except Exception:
                pass
            await refuse(writer, wait or REQ_WINDOW)
            writer.close(); return

        # 2. too many open connections from this client
        if per_ip[key] >= MAX_PER_IP:
            writer.close(); return
        per_ip[key] += 1

        out = b"no\n"
        try:
            try:
                line = await asyncio.wait_for(reader.readline(), timeout=2)
            except asyncio.TimeoutError:
                line = b""                      # silent client = no argument
            arg = line[:MAX_LEN].decode("ascii", "ignore").strip().replace("\x00", "")

            # 3. every submitted answer is charged up front
            if arg:
                secs = charge_attempt(key, time.monotonic())
                if secs:
                    await refuse(writer, secs)
                    return

            cmd = [sys.executable, script] + ([arg] if arg else [])
            async with sem:
                proc = await asyncio.create_subprocess_exec(
                    *cmd, stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.DEVNULL, cwd=BASE)
                try:
                    data, _ = await asyncio.wait_for(proc.communicate(), timeout=TIMEOUT)
                    out = data[:4096] or b"no\n"
                except asyncio.TimeoutError:
                    proc.kill()

            # 4. a correct answer clears the record and the strikes
            if arg and out.strip() != b"no":
                attempts.pop(key, None)
                strikes.pop(key, None)

            writer.write(out)
            await writer.drain()
        except Exception:
            try: writer.write(b"no\n")
            except Exception: pass
        finally:
            per_ip[key] -= 1
            writer.close()
    return handle

async def main():
    servers = [await asyncio.start_server(make_handler(s), BIND, p, limit=1024)
               for p, s in LEVELS.items()]
    await asyncio.gather(*(s.serve_forever() for s in servers))

asyncio.run(main())
