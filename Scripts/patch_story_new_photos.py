"""
Adds a "N new photos recently added - Click here to see more photos" prompt at the
end of every blog story (after the story text, before the "Enjoyed this story?" card).

It opens the SAME page as the hero banner (it clicks that banner), uses the SAME count
and the SAME 14-day rule (it is filled in by markNewPhotos), and hides itself when
there is nothing new.

Four small changes to Claude_mohangraphy.py:
  1. HTML  : the prompt block, inserted before the story-end-card
  2. CSS   : styling for the block
  3. JS    : helper function that opens the "recently added" page
  4. JS    : markNewPhotos() fills in the count and shows/hides the block

Usage:
  python3 patch_story_new_photos.py           # dry run: checks anchors, changes nothing
  python3 patch_story_new_photos.py --apply   # backup, patch, syntax-check
"""
import os, sys, shutil, datetime, py_compile

TARGET = os.environ.get("PATCH_TARGET",
         "/Users/ncm/Pictures/Mohangraphy/Scripts/Claude_mohangraphy.py")
APPLY = "--apply" in sys.argv

# 1 ── HTML (inside the Python string-building code for each post)
HTML_ANCHOR = "+ '<div class=\"story-end-card\">'"
HTML_NEW = r'''+ '<div class="story-new-photos" style="display:none">'
                  '<div class="story-new-photos-text"></div>'
                  '<button class="story-end-gallery-btn" onclick="openNewPhotosFromStory()">Click here to see more photos &rarr;</button>'
                  '</div>\n'
                ''' + HTML_ANCHOR

# 2 ── CSS
CSS_ANCHOR = ".story-end-card {\n"
CSS_NEW = r'''/* "Recently added photos" prompt at the end of a story */
.story-new-photos {
  margin: clamp(28px,4vw,44px) 0 0;
  padding: 18px 22px;
  border: 1px solid rgba(201,169,110,0.35);
  background: rgba(201,169,110,0.05);
  display: flex; align-items: center; justify-content: space-between;
  gap: 14px 20px; flex-wrap: wrap;
}
.story-new-photos-text {
  font-family: 'Montserrat', sans-serif;
  font-size: 11px; letter-spacing: 2px; text-transform: uppercase;
  color: var(--gold); line-height: 1.7; flex: 1 1 220px;
}
'''

# 3 ── JS helper
JS_ANCHOR_1 = "var _newPhotosMarked = false;\n"
JS_NEW_1 = r'''/* Opens the same "Recently Added" page as the hero banner */
function openNewPhotosFromStory(){
  var b = document.getElementById('new-photos-banner');
  if(b && b.click){ b.click(); }
  else if(typeof showNewPhotos === 'function'){ showNewPhotos(); }
}
'''

# 4 ── JS: fill in / show / hide the prompt inside markNewPhotos()
JS_ANCHOR_2 = "  /* Always update the banner label with the correct message */\n"
JS_NEW_2 = r'''  /* Story pages: show the "recently added" prompt only when there is something new */
  document.querySelectorAll('.story-new-photos').forEach(function(box){
    var t = box.querySelector('.story-new-photos-text');
    if(uniqueCount > 0){
      if(t) t.textContent = uniqueCount + (uniqueCount === 1 ? ' new photo' : ' new photos')
        + ' recently added to the Collections';
      box.style.display = 'flex';
    } else {
      box.style.display = 'none';
    }
  });
'''


def main():
    if not os.path.exists(TARGET):
        sys.exit("Not found: " + TARGET)
    src = open(TARGET, encoding="utf-8").read()

    if "story-new-photos" in src:
        sys.exit("Already patched (story-new-photos found). Nothing to do.")

    checks = (("html anchor", HTML_ANCHOR), ("css anchor", CSS_ANCHOR),
              ("js anchor 1", JS_ANCHOR_1), ("js anchor 2", JS_ANCHOR_2))
    for label, anchor in checks:
        n = src.count(anchor)
        print("  %-12s found %d time(s)" % (label, n))
        if n != 1:
            sys.exit("Expected exactly 1 match for the %s - stopping, nothing changed." % label)

    new = src.replace(HTML_ANCHOR, HTML_NEW)
    new = new.replace(CSS_ANCHOR, CSS_NEW + CSS_ANCHOR)
    new = new.replace(JS_ANCHOR_1, JS_NEW_1 + JS_ANCHOR_1)
    new = new.replace(JS_ANCHOR_2, JS_NEW_2 + JS_ANCHOR_2)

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
