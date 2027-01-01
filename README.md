# CSSM Mono

[![Release](https://github.com/Fyennyi/cssm-mono/actions/workflows/release.yml/badge.svg)](https://github.com/Fyennyi/cssm-mono/actions/workflows/release.yml)

![CSSM](docs/logo.svg)

A monospaced logo font with a **CSSM** ligature: the top terminal of the first "S" is cut off, and the bottom terminal of the second.

Based on **Noto Mono 1.00**. The repository holds no font binaries: `build.py` downloads the original, verifies its checksum and generates Regular and Bold.

## Download

Get [Regular](https://github.com/Fyennyi/cssm-mono/releases/latest/download/CSSMMono-Regular.ttf) or [Bold](https://github.com/Fyennyi/cssm-mono/releases/latest/download/CSSMMono-Bold.ttf) from the latest release. Older versions are on the [Releases](https://github.com/Fyennyi/cssm-mono/releases) page.

## Build

Requires Python 3.10+ and an internet connection on the first run.

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python build.py
```

Output: `dist/CSSMMono-Regular.ttf` and `dist/CSSMMono-Bold.ttf`.

## Ligature

| OpenType feature | Effect |
|---|---|
| `calt` (usually on by default) | replaces an `SS` pair with the two cut "S" glyphs |
| `ss01` | cuts the top of every `S` |
| `ss02` | cuts the bottom of every `S` |

`calt` applies to any pair of capital `SS`, not only inside `CSSM`. The cut glyphs are also available at `U+E000` and `U+E001`.

```css
@font-face {
  font-family: "CSSM Mono";
  src: url("CSSMMono-Regular.ttf");
}

.logo {
  font-family: "CSSM Mono", monospace;
  font-variant-ligatures: contextual;
}
```

## How it works

- The source is [`NotoMono-Regular.ttf`](https://github.com/notofonts/noto-fonts/blob/8ef14e6c606a7a0ef3943b9ca01fd49445620d79/hinted/NotoMono-Regular.ttf) from `notofonts/noto-fonts`, pinned by commit and SHA-256.
- The cuts are made by subtracting rectangles from the "S" outline, as defined by `CUTS` in `build.py`.
- Noto Mono has no bold weight, so Bold is synthesized by expanding every contour by 24 units.
- Hinting is removed from the generated fonts.

## Contributing

Contributions are welcome and appreciated! Here's how you can contribute:

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

Please make sure to update tests as appropriate and adhere to the existing coding style.

## License

The font and the build code are distributed under the [SIL Open Font License 1.1](OFL.txt).

Noto is a trademark of Google Inc. This project is not affiliated with or endorsed by Google or Monotype.
