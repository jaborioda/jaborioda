# Editing the card

1. Change the words in `profile.json`. Rows with an empty value stay hidden until you fill them in.
2. Change the colours in `THEMES` at the top of `build.py`.
3. Change the picture in `art.txt`, by hand or with `python3 art.py photo.jpg > art.txt`. If the number of rows changes, update `art_colors` in `profile.json`.
4. Run `python3 build.py` and commit the two SVG files.

`"style"` in `profile.json` picks the layout: `still-water`, `plan` or `pipeline`.
