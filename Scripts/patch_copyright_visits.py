"""
1. Visit count: still recorded for every non-owner visitor, but the number is no longer
   shown to them. Owner devices (marked via ?owner=yes or admin unlock) still see it.
2. Copyright line: "(c) 2026 N C Mohan - Mohangraphy - All rights reserved"
   The year is worked out at build time: "2026" this year, "2026-2027" from January 2027, etc.
   Applied to the footer and to the photo viewer panel.

Three small replacements in Claude_mohangraphy.py.

Usage:
  python3 patch_copyright_visits.py           # dry run: checks anchors, changes nothing
  python3 patch_copyright_visits.py --apply   # backup, patch, syntax-check
"""
import os, sys, shutil, datetime, py_compile

TARGET = os.environ.get("PATCH_TARGET",
         "/Users/ncm/Pictures/Mohangraphy/Scripts/Claude_mohangraphy.py")
APPLY = "--apply" in sys.argv

# build-time expression for the year(s): 2026, then 2026-2027, 2026-2028, ...
YEAR_EXPR = ("(lambda _y: '2026' if _y <= 2026 else '2026&ndash;' + str(_y))"
             "(__import__('datetime').date.today().year)")

# 1 ── footer line
FOOTER_OLD = r"""'    <div class="footer-copy">&copy; ' + photographer + ' &middot; All rights reserved &middot; Mohangraphy<span id="visit-count"></span></div>\n'"""
FOOTER_NEW = ("""'    <div class="footer-copy">&copy; ' + """ + YEAR_EXPR +
              r""" + ' ' + photographer + ' &middot; Mohangraphy &middot; All rights reserved<span id="visit-count"></span></div>\n'""")

# 2 ── photo viewer panel
VIEWER_OLD = r"""'    <div class="img-modal-copyright">&copy; N C Mohan &middot; All rights reserved</div>\n'"""
VIEWER_NEW = ("""'    <div class="img-modal-copyright">&copy; ' + """ + YEAR_EXPR +
              r""" + ' N C Mohan &middot; All rights reserved</div>\n'""")

# 3 ── JS: visitors are counted but not shown the number
JS_OLD = r"""if(el&&next>0) el.textContent=' \u00b7 '+next.toLocaleString()+' visits';"""
JS_NEW = r"""/* visitor count is recorded but never shown - only owner devices see it (owner branch above) */"""

SENTINEL = "only owner devices see it"


def main():
    if not os.path.exists(TARGET):
        sys.exit("Not found: " + TARGET)
    src = open(TARGET, encoding="utf-8").read()

    if SENTINEL in src:
        sys.exit("Already patched. Nothing to do.")

    for label, old in (("footer line", FOOTER_OLD), ("viewer line", VIEWER_OLD),
                       ("visit-count js", JS_OLD)):
        n = src.count(old)
        print("  %-15s found %d time(s)" % (label, n))
        if n != 1:
            sys.exit("Expected exactly 1 match for the %s - stopping, nothing changed." % label)

    new = src.replace(FOOTER_OLD, FOOTER_NEW)
    new = new.replace(VIEWER_OLD, VIEWER_NEW)
    new = new.replace(JS_OLD, JS_NEW)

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
