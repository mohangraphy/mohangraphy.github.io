"""
Hero slideshow on phones/tablets: show the WHOLE photo (portrait or landscape)
instead of cropping it to fill the screen.

One small CSS addition to Claude_mohangraphy.py, placed right after the .slide.active rule:
  - at <=1024px wide (same breakpoint as the mobile header): object-fit: contain
  - the photo starts below the fixed header, so its top is not hidden under it
  - desktop (>1024px) keeps the full-bleed look

Usage:
  python3 patch_hero_mobile_fit.py           # dry run: checks anchor, changes nothing
  python3 patch_hero_mobile_fit.py --apply   # backup, patch, syntax-check
"""
import os, re, sys, shutil, datetime, py_compile

TARGET = os.environ.get("PATCH_TARGET",
         "/Users/ncm/Pictures/Mohangraphy/Scripts/Claude_mohangraphy.py")
APPLY = "--apply" in sys.argv

ANCHOR = ".slide.active { opacity: 1; }\n"
NEW = r'''
/* Phones & tablets: show the whole photo (portrait or landscape) instead of cropping it */
@media (max-width: 1024px) {
  .slide {
    top: var(--hdr); bottom: 0; left: 0; right: 0;
    width: 100%; height: calc(100% - var(--hdr));
    object-fit: contain; object-position: center center;
  }
}
'''


def main():
    if not os.path.exists(TARGET):
        sys.exit("Not found: " + TARGET)
    src = open(TARGET, encoding="utf-8").read()

    if "Phones & tablets: show the whole photo" in src:
        sys.exit("Already patched. Nothing to do.")

    n = src.count(ANCHOR)
    print("  css anchor   found %d time(s)" % n)
    if n != 1:
        sys.exit("Expected exactly 1 match for the css anchor - stopping, nothing changed.")

    others = len(re.findall(r"^\s*\.slide\b", src, re.M))
    print("  .slide rules in file: %d (expected 2: .slide and .slide.active)" % others)
    if others != 2:
        print("  NOTE: other .slide rules exist - tell Claude before applying, they may override this.")

    new = src.replace(ANCHOR, ANCHOR + NEW)

    if not APPLY:
        print("\nDry run OK. Re-run with --apply to patch.")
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
    print("Next: run your normal build/deploy, then hard refresh / Private Window on your phone.")


main()
