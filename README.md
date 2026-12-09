# cmos site

the website for cmos: chips made by olin students.

## files

- `index.html` is the whole site. markup, styles, script and graphics are all inline.
- `src/index.src.html` is the page template.
- `src/build.py` draws the logo, the wafer map and the die strips, and fills the template.

## open it

double-click `index.html`. it runs straight from the file. no server, no sign-in.

## host it

put `index.html` on any static host. github pages works.

## change it

edit `src/index.src.html` for copy and styles, or `src/build.py` for the graphics. then rebuild:

    python3 src/build.py src/index.src.html index.html

needs python 3 and nothing else. quick fixes can go straight into `index.html`, but the next rebuild overwrites them.

## notes

- the type is inter for text and martian mono for labels, both loaded from google fonts. offline they fall back to system fonts.
- the site is light mode only, in sentence case.
