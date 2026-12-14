# Release Workflow

## README

Use this section order:

1. centered 128×128 logo
2. title and one-line description
3. badges: manifest v3, version, colors-only, license
4. centered large promo preview
5. Overview
6. Design Concept with color table and three design choices
7. Features
8. Screenshots side by side
9. Installation — load unpacked and package note
10. Store listing copy
11. Project structure
12. Regenerating assets
13. License

Use raw GitHub URLs for README images. If replacing an image after the README has been published, append `?v=2`, `?v=3`, etc., only to `<img src>` lines.

## Git and GitHub

- Commit before creating the repo.
- Create a public repo under `vaxicy/<slug>` unless the user provides another owner.
- Use `gh repo view` first; if it exists, reuse it.
- Push with retries for TLS/API transient failures.
- Report the repo as a clickable Markdown link: `[slug](https://github.com/vaxicy/slug)`.
- Verify local and remote HEAD when a push looked uncertain.

## Packaging

Package when creating a remote repo, or when explicitly requested.

Upload zip contains only files Chrome needs:

- `manifest.json`
- `manifest.icons["128"]`
- every `manifest.theme.images.theme_ntp_background` value when present

Do not include scripts, README, source files, promo images, or `Cached Theme.pak`.

Name:

```text
<slug>-1.0.0.zip
```

Output location preferred by the user:

```text
D:/迅雷下载/vibe coding/<slug>-1.0.0.zip
```

Run `testzip()` and print the file list.

## Store description

Give one short English paragraph directly:

- palette and surfaces
- readability
- solid colors / no wallpaper / no scripts or permissions
- no bullet list, no summary, no marketing fluff

Example shape:

```text
<Theme> is a <mood> Chrome theme with a <frame>, a <toolbar> and a <page>. <Ink> keeps every tab, bookmark and toolbar icon readable, with <accent> accents. Solid colors only, no wallpaper.
```

After creating the remote, provide package path, store description, and clickable repo link in the final reply.
