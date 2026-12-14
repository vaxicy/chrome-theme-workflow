# Real Screenshot Redaction

## Source requirements

The user provides a screenshot of the installed theme in real Chrome. Capture should include:

- tab strip and active tab
- address bar and toolbar
- bookmark bar
- New Tab content down through shortcuts
- window control buttons at top right

Record actual image size. Never assume a previous theme's coordinates.

## Calibration workflow

1. Read the image with Pillow and print size.
2. Sample dominant colors at known clean points: frame, toolbar, bookmark bar, page, caption panel.
3. Save zoomed crops: top strip, right/top toolbar area, bookmark bar.
4. Find exact vertical boundaries:
   - tab strip usually ends at `y=30` or `y=31`
   - the next row may be a 1 px antialiased edge
   - toolbar starts after that
   - bookmark bar usually ends just before the page begins
5. Find exact horizontal ranges:
   - second tab
   - extension icons
   - personal bookmarks
   - NTP avatar
6. Write the rectangles into `theme.config.json`.

## Redaction rules

- Cover second tab with the frame color; preserve the real caption panel.
- Cover extension icons with toolbar color; preserve the three-dot menu.
- Cover bookmark names/icons with toolbar color; preserve apps-grid button and separator.
- Cover NTP avatar row by row from a clean neighbor to avoid a rectangular patch.
- If a fill ends too far, it creates a visible step. Match exact native edges and preserve the antialiased row separately.
- Do not remove AI pills or the Google Doodle unless the user asks.

## Fit to 1280×800

- Stretch the full browser image to 1280×800.
- Do not add color bars.
- Do not crop the browser frame or window controls.
- A 4–6% stretch is acceptable; cropping is not.

## Mandatory visual QA

Open the generated PNG and zoom into:

- bookmark bar left and right ends
- toolbar icons and three-dot menu
- tab strip right edge / caption panel
- NTP avatar area

Confirm no residue, no seam, no protrusion, and no cut-off window buttons.
