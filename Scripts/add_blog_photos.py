import os, re, sys, json, shutil

ROOT  = "/Users/ncm/Pictures/Mohangraphy"
DEST  = os.path.join(ROOT, "Photos/Blog")
SRC   = os.path.expanduser("~/Pictures/BLog PHotos-rajasthan")
BLOG  = os.path.join(ROOT, "Scripts/blog_posts.json")
POST  = "Rajasthan"          # id of the post whose photos are in SRC
APPLY = "--apply" in sys.argv

posts = json.load(open(BLOG, encoding="utf-8"))
body  = next(p for p in posts if p.get("id") == POST)["body"]
WANTED = [m.group(1).strip() for m in
          re.finditer(r'\[photo:\s*([^\]|]+?)\s*(?:\|[^\]]*)?\]', body, re.I)]
print("Names the blog post expects:", len(WANTED))

if not os.path.isdir(SRC):
    sys.exit("Folder not found: " + SRC + "\nCheck the name with: ls ~/Pictures | grep -i blog")
files = {f.lower(): f for f in os.listdir(SRC) if not f.startswith('.')}

if APPLY:
    os.makedirs(DEST, exist_ok=True)

missing = []
for name in WANTED:
    src = files.get(name.lower())
    if not src:
        print("  MISSING  ", name)
        missing.append(name)
        continue
    print("  ok       ", name)
    if not APPLY:
        continue
    shutil.copy2(os.path.join(SRC, src), os.path.join(DEST, name))
    for base in ("Thumbs", "Web"):          # force the build to regenerate these
        stale = os.path.join(ROOT, base, "Photos/Blog", name)
        if os.path.exists(stale):
            os.remove(stale)

extra = sorted(set(files.values()) - {files.get(n.lower()) for n in WANTED})
if extra:
    print("\nIn the folder but not used by the post:", ", ".join(extra))
print("\n" + ("Done." if APPLY and not missing else
              "Fix the MISSING names first." if missing else
              "Dry run OK. Re-run with --apply."))
