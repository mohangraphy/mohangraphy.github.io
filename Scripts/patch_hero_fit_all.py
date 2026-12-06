"""
Hero slideshow: fit the WHOLE photo to the screen on every device (phone, iPad, laptop),
instead of zooming/cropping it to fill the screen.

Works from either starting point:
  A) you already applied patch_hero_mobile_fit.py  -> its phone-only block is replaced
  B) you have not applied it                       -> the all-screens block is added

Usage:
  python3 patch_hero_fit_all.py           # dry run: checks everything, changes nothing
  python3 patch_hero_fit_all.py --apply   # backup, patch, syntax-check
"""
import os, sys, shutil, datetime, py_compile

TARGET = os.environ.get("PATCH_TARGET",
         "/Users/ncm/Pictures/Mohangraphy/Scripts/Claude_mohangraphy.py")
APPLY = "--apply" in sys.argv

ANCHOR = ".slide.active { opacity: 1; }\n"

# exactly what patch_hero_mobile_fit.py inserted
OLD_BLOCK = r'''
/* Phones & tablets: show the whole photo (portrait or landscape) instead of cropping it */
@media (max-width: 1024px) {
  .slide {
    top: var(--hdr); bottom: 0; left: 0; right: 0;
    width: 100%; height: calc(100% - var(--hdr));
    object-fit: contain; object-position: center center;
  }
}
'''

NEW_BLOCK = r'''
/* All screens: show the whole photo, scaled to fit (no zooming or cropping) */
.slide {
  top: var(--hdr); bottom: 0; left: 0; right: 0;
  width: 100%; height: calc(100% - var(--hdr));
  object-fit: contain; object-position: center center;
}
'''


def main():
    if not os.path.exists(TARGET):
        sys.exit("Not found: " + TARGET)
    src = open(TARGET, encoding="utf-8").read()

    if "All screens: show the whole photo" in src:
        sys.exit("Already patched. Nothing to do.")

    if src.count(OLD_BLOCK) == 1:
        print("  Found the phone-only block from the earlier patch -> replacing it")
        new = src.replace(OLD_BLOCK, NEW_BLOCK)
    elif "Phones & tablets: show the whole photo" in src:
        sys.exit("The earlier phone-only block is there but was edited - stopping, nothing changed.")
    elif src.count(ANCHOR) == 1:
        print("  Earlier patch not applied -> adding the all-screens block")
        new = src.replace(ANCHOR, ANCHOR + NEW_BLOCK)
    else:
        sys.exit("Could not find the .slide.active anchor exactly once - stopping, nothing changed.")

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
    print("Next: run your normal build/deploy, then hard refresh (Cmd+Shift+R).")


main()
