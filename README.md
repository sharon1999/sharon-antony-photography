# Sharon Antony Photography

Portfolio website for Sharon Antony (@canon_ishtam), wedding, event and portrait photographer in Trivandrum.

- `build.py` builds the static site into `site/` from the photo lists at the top (photos come from the local `ig-library/` folder next to this repo).
- `src/` holds the shared CSS and JS.
- `site/` is what Vercel serves (`vercel.json` at the top sets the output folder; no build step).

Update: edit the lists in `build.py`, run `python3 build.py`, commit and push. Vercel redeploys on every push.
