#!/usr/bin/env python3
import asyncio, os, sys
from collections import defaultdict

BASE      = os.path.dirname(os.path.abspath(__file__))
PORT_BASE = int(os.environ.get("BADSEED_PORT_BASE", "1337"))
BIND      = os.environ.get("BADSEED_BIND", "0.0.0.0")
LEVELS    = {PORT_BASE + i: os.path.join(BASE, "levels", f"level{i+1}.py") for i in range(4)}

MAX_LEN, TIMEOUT, MAX_CONC, MAX_PER_IP = 256, 5, 20, 5
per_ip = defaultdict(int)

def make_handler(script):
    sem = asyncio.Semaphore(MAX_CONC)
    async def handle(reader, writer):
        ip = writer.get_extra_info("peername")[0]
        if per_ip[ip] >= MAX_PER_IP:
            writer.close(); return
        per_ip[ip] += 1
        out = b"no\n"
        try:
            try:
                line = await asyncio.wait_for(reader.readline(), timeout=2)
            except asyncio.TimeoutError:
                line = b""                      # silent client = no argument
            arg = line[:MAX_LEN].decode("ascii", "ignore").strip().replace("\x00", "")
            cmd = [sys.executable, script] + ([arg] if arg else [])
            async with sem:
                proc = await asyncio.create_subprocess_exec(
                    *cmd, stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.DEVNULL, cwd=BASE)
                try:
                    data, _ = await asyncio.wait_for(proc.communicate(), timeout=TIMEOUT)
                    out = data[:4096] or b"timeout\n"
                except asyncio.TimeoutError:
                    proc.kill()
            writer.write(out)
            await writer.drain()
        except Exception:
            try: writer.write(b"error\n")
            except Exception: pass
        finally:
            per_ip[ip] -= 1
            writer.close()
    return handle

async def main():
    servers = [await asyncio.start_server(make_handler(s), BIND, p, limit=1024)
               for p, s in LEVELS.items()]
    await asyncio.gather(*(s.serve_forever() for s in servers))

asyncio.run(main())