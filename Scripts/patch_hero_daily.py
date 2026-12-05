"""
Hero slideshow -> a fresh random set each day, drawn from ALL Collections photos,
spread evenly across the four genres.

Three small changes to Claude_mohangraphy.py:
  1. Python: build hero_pool = {genre: [thumb paths]} from cat_city_map
  2. Python: add "heroPool" to MOHAN_CONFIG
  3. JS: pick 15 slides from heroPool, seeded by today's date (IST)
Falls back to the old heroThumbs (Megamalai) if the pool is ever empty.

Usage:
  python3 patch_hero_daily.py           # dry run: checks everything, changes nothing
  python3 patch_hero_daily.py --apply   # makes a backup, patches, syntax-checks
"""
import os, sys, shutil, datetime, py_compile

TARGET = os.environ.get("PATCH_TARGET",
         "/Users/ncm/Pictures/Mohangraphy/Scripts/Claude_mohangraphy.py")
APPLY = "--apply" in sys.argv

# ── 1. Python: build the per-genre pool (inserted right after hero_thumb_paths) ──
PY_ANCHOR = "    hero_thumb_paths = [thumb_map.get(p, p) for p in hero_slides]\n"
PY_ADD = r'''
    # Hero pool — every Collections photo, grouped by genre (blog photos excluded).
    # The browser picks that day's slides from this; hero_thumb_paths above is the fallback.
    hero_pool = {}
    for _hcat in CAT_ORDER:
        _seen, _lst = set(), []
        for _region in ('India', 'Overseas'):
            for _top in cat_city_map.get(_hcat, {}).get(_region, {}).values():
                for _paths in (_top.values() if isinstance(_top, dict) else [_top]):
                    for _p in _paths:
                        if _p not in _seen:
                            _seen.add(_p)
                            _lst.append(thumb_map.get(_p, _p))
        hero_pool[_hcat] = _lst
'''

# ── 2. Config: pass the pool to the page ──
CFG_ANCHOR = '        "heroThumbs":   hero_thumb_paths,\n'
CFG_ADD    = '        "heroPool":     hero_pool,\n'

# ── 3. JS: choose today's slides ──
JS_ANCHOR = "  var thumbs = window.MOHAN_CONFIG.heroThumbs;\n"
JS_NEW = r'''  var thumbs = window.MOHAN_CONFIG.heroThumbs;
  /* Daily random set: same for every visitor on a given day (IST), new each day */
  try {
    var pool = window.MOHAN_CONFIG.heroPool || {};
    var ist  = new Date(Date.now() + 19800000);
    var seed = ist.getUTCFullYear()*10000 + (ist.getUTCMonth()+1)*100 + ist.getUTCDate();
    var rnd  = function(){
      seed = (seed + 0x6D2B79F5) | 0;
      var t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    var shuffle = function(a){
      a = a.slice();
      for (var i = a.length - 1; i > 0; i--){
        var j = Math.floor(rnd() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t;
      }
      return a;
    };
    var lists = shuffle(Object.keys(pool)).map(function(k){ return shuffle(pool[k]); })
                  .filter(function(l){ return l.length; });
    var picked = [];
    for (var n = 0; picked.length < 15 && lists.some(function(l){ return l.length > n; }); n++){
      lists.forEach(function(l){ if (l.length > n && picked.length < 15) picked.push(l[n]); });
    }
    if (picked.length) thumbs = picked;
  } catch(e) {}
'''

# ── 4. Cosmetic: build summary line ──
PRINT_OLD = '(Megamalai, 3s rotation)'
PRINT_NEW = '(fallback only; live slideshow = daily random from Collections, 3s rotation)'


def main():
    if not os.path.exists(TARGET):
        sys.exit("Not found: " + TARGET)
    src = open(TARGET, encoding="utf-8").read()

    if "hero_pool" in src:
        sys.exit("Already patched (hero_pool found). Nothing to do.")

    for label, anchor in (("python anchor", PY_ANCHOR),
                          ("config anchor", CFG_ANCHOR),
                          ("js anchor", JS_ANCHOR)):
        n = src.count(anchor)
        print("  %-14s found %d time(s)" % (label, n))
        if n != 1:
            sys.exit("Expected exactly 1 match for the %s - stopping, nothing changed." % label)

    new = src.replace(PY_ANCHOR, PY_ANCHOR + PY_ADD)
    new = new.replace(CFG_ANCHOR, CFG_ANCHOR + CFG_ADD)
    new = new.replace(JS_ANCHOR, JS_NEW)
    if new.count(PRINT_OLD) == 1:
        new = new.replace(PRINT_OLD, PRINT_NEW)

    if not APPLY:
        print("\nDry run OK - all anchors matched once. Re-run with --apply to patch.")
        return

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = TARGET + ".bak-" + stamp
    shutil.copy2(TARGET, backup)
    open(TARGET, "w", encoding="utf-8").write(new)
    try:
        py_compile.compile(TARGET, doraise=True)
    except py_compile.PyCompileError as e:
        shutil.copy2(backup, TARGET)
        sys.exit("Syntax check FAILED, original restored.\n" + str(e))
    print("\nPatched OK. Backup: " + backup)
    print("Next: run your normal build/deploy, then hard refresh (Cmd+Shift+R).")


main()
