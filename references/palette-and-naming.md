# Palette Evaluation And Naming

## Sampling

1. Open the palette image with Pillow.
2. Choose a clean vertical strip inside each color band; ignore labels and borders.
3. Use `Counter` to get the dominant RGB value per band.
4. Report exact hex values before judging.

## Contrast math

Use WCAG relative luminance:

```python
def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

def L(hex_color):
    h = hex_color.lstrip('#')
    r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return .2126 * lin(r) + .7152 * lin(g) + .0722 * lin(b)

def contrast(a, b):
    x, y = sorted([L(a), L(b)], reverse=True)
    return (x + .05) / (y + .05)
```

## Clash judgment

- Single-hue brightness ramp: safe.
- Two muted families with a shared temperature or a neutral bridge: usually safe.
- One cool accent in a warm ramp: safe if small.
- Two saturated opposing hues at similar luminance: likely clash.
- If all colors are pale and close in luminance, it is not clashing but will look flat; add a deep ink and choose separated surfaces.
- If a dark candidate is only 4.0–4.4:1 on the page, derive a deeper ink outside the palette.

## Surface assignment

Prefer the widest luminance span:

- darkest muted color → frame
- second dark/mid color → toolbar
- lightest color → NTP page
- saturated accent → buttons, small area
- odd one-out hue → accent only

Avoid assigning two colors with contrast under 1.6:1 to adjacent large surfaces.

## Naming

Generate 10 options with both display name and folder slug:

```text
Display Name → slug-theme/
```

Rules:

- slug is lowercase hyphenated english
- prefer 1–3 word display names
- avoid existing directories under `Chrome-themes/`
- names should evoke the palette family: botanical, linen, dusk, journal, orchard, ink, etc.
- recommend top 3 and explain why each fits

Always list existing-name check as done before presenting options.
