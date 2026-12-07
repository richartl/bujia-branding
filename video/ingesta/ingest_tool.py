#!/usr/bin/env python3
"""State/manifest helper for ingest.sh (no network, no secrets)."""
import argparse, json, os, sys, time

MEDIA_EXT = {".mov",".mp4",".m4v",".heic",".heif",".jpg",".jpeg",".png",".dng",".gif",".tiff",".tif",".aae",".cr2",".arw",".raf",".nef"}

def load(p):
    try: return json.load(open(p))
    except FileNotFoundError: return {"uploaded": {}}
def save(p, d):
    tmp = p + ".tmp"; json.dump(d, open(tmp, "w"), indent=1, ensure_ascii=False); os.replace(tmp, p)
def key(name, size): return f"{name}|{size}"

def mirror_files(mirror):
    for n in sorted(os.listdir(mirror)):
        p = os.path.join(mirror, n)
        if n.startswith(".") or n.endswith(".part") or not os.path.isfile(p): continue
        if os.path.splitext(n)[1].lower() not in MEDIA_EXT: continue
        yield n, p, os.path.getsize(p)

def cmd_pending(a):
    st = load(a.state)["uploaded"]
    res = [{"name": n, "size": s} for n, p, s in mirror_files(a.mirror) if key(n, s) not in st]
    print(json.dumps(res))

def cmd_stage(a):
    st = load(a.state)["uploaded"]
    os.makedirs(a.staging, exist_ok=True)
    items = []
    for n, p, s in mirror_files(a.mirror):
        if key(n, s) in st: continue
        dst = os.path.join(a.staging, n)
        if not os.path.exists(dst):
            try: os.link(p, dst)
            except OSError:
                import shutil; shutil.copy2(p, dst)
        items.append({"name": n, "size": s, "path": dst, "over_limit": s > a.limit_mb * 1024 * 1024})
    man = {"created": time.strftime("%Y-%m-%d %H:%M:%S %z"), "drive_account": "bujiaprojectmusic@gmail.com",
           "drive_parent_id": a.parent, "subfolder": a.folder, "staging_dir": a.staging,
           "upload_limit_mb": a.limit_mb, "items": items}
    json.dump(man, open(a.out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({"count": len(items), "over_limit": sum(i["over_limit"] for i in items), "bytes": sum(i["size"] for i in items)}))

def cmd_mark(a):
    man = json.load(open(a.manifest)); d = load(a.state)
    only = set(a.only or [])
    ids = dict(x.split("=", 1) for x in (a.drive_id or []))
    n = 0
    for it in man["items"]:
        if only and it["name"] not in only: continue
        if not only and it.get("over_limit") and not a.include_over_limit: continue
        d["uploaded"][key(it["name"], it["size"])] = {"name": it["name"], "size": it["size"], "folder": man["subfolder"],
            "drive_id": ids.get(it["name"]), "at": time.strftime("%Y-%m-%d %H:%M:%S %z")}
        n += 1
    save(a.state, d); print(f"marked {n} item(s) as uploaded")

def cmd_baseline(a):  # mark everything currently in mirror as handled (no upload)
    d = load(a.state); n = 0
    for nme, p, s in mirror_files(a.mirror):
        d["uploaded"][key(nme, s)] = {"name": nme, "size": s, "folder": "(baseline, not uploaded)", "at": time.strftime("%Y-%m-%d %H:%M:%S %z")}; n += 1
    save(a.state, d); print(f"baseline: {n} item(s) marked as already handled")

def cmd_list(a):
    d = load(a.state)["uploaded"]
    for v in sorted(d.values(), key=lambda v: v["at"]): print(f'{v["at"]}  {v["name"]}  {v["size"]}  -> {v["folder"]}')
    print(f"{len(d)} total")

ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="c", required=True)
def add(name, fn, *args):
    s = sub.add_parser(name); s.set_defaults(f=fn)
    for flag, kw in args: s.add_argument(flag, **kw)
    return s
add("pending", cmd_pending, ("--mirror", dict(required=True)), ("--state", dict(required=True)))
add("stage", cmd_stage, ("--mirror", dict(required=True)), ("--state", dict(required=True)), ("--staging", dict(required=True)),
    ("--folder", dict(required=True)), ("--parent", dict(required=True)), ("--limit-mb", dict(type=int, default=95)), ("--out", dict(required=True)))
add("mark", cmd_mark, ("--state", dict(required=True)), ("--manifest", dict(required=True)), ("--only", dict(nargs="*")),
    ("--drive-id", dict(nargs="*")), ("--include-over-limit", dict(action="store_true")))
add("baseline", cmd_baseline, ("--mirror", dict(required=True)), ("--state", dict(required=True)))
add("list", cmd_list, ("--state", dict(required=True)))
a = ap.parse_args(); a.f(a)
