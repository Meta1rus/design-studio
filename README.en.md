# Design Studio

[По-русски](README.md) · [Download skill](https://raw.githubusercontent.com/Meta1rus/design-studio/main/downloads/design-ui.zip) · [Codex plugin](https://raw.githubusercontent.com/Meta1rus/design-studio/main/downloads/design-studio-plugin.zip) · [Source code](https://github.com/Meta1rus/design-studio/archive/refs/heads/main.zip) · [Example brief](examples/try-it.md) · [Issues](https://github.com/Meta1rus/design-studio/issues/new/choose)

**A UI design skill for coding agents.** Use `design-ui` to plan a page, revise a single screen, or check an implementation. It works with real copy, includes a Russian UX writing guide and checks whether local font files cover the characters you need. The core instructions are in Russian. Ask your agent to respond in your preferred language.

![A draft assignment form. Changing the label from Continue to Submit for review makes the outcome explicit. Black type on teal also passes the normal text contrast threshold.](examples/contrast.svg)

## Quick start

Run this command from your project directory with Node.js available.

```sh
npx skills add Meta1rus/design-studio --skill design-ui -a codex
```

Open a new chat for the project and try this prompt.

> $design-ui Review the first screen from a first-time visitor’s perspective. Show three concrete usability problems, rewrite the confusing labels and explain how the layout should change on a phone. Keep the code unchanged.

For manual installation, copy the entire [design-ui](plugins/design-studio/skills/design-ui) folder from [design-ui.zip](https://raw.githubusercontent.com/Meta1rus/design-studio/main/downloads/design-ui.zip) into your project's `.agents/skills/` or your user's `~/.agents/skills/`. The [plugin ZIP](https://raw.githubusercontent.com/Meta1rus/design-studio/main/downloads/design-studio-plugin.zip) packages the same skill with a plugin manifest. See [SHA-256 checksums](downloads/SHA256SUMS). Use one installation method. The [optional full build](STUDIO.md) adds six specialist skills.

## Local checks

With Python 3.9+ in the downloaded repository, run this example. The first pair intentionally fails, so the process exits with code 1.

```sh
python3 plugins/design-studio/skills/design-ui/scripts/check_ui.py --pair text FFFFFF 0D9488 --pair text 000000 0D9488
```

The checker compares unrounded ratios for opaque sRGB colours. Use `text` for standard text (4.5:1), `large` for large text and `control` for essential non-text cues (3:1). See [WCAG text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html).

For local font files, install FontTools in a virtual environment. WOFF2 also needs Brotli. Replace the sample path with your own font.

```sh
python3 -m pip install fonttools brotli
python3 plugins/design-studio/skills/design-ui/scripts/check_ui.py --font ./font.woff2 --text "Ёжевика, Йошкар-Ола, № 12, 1 250 ₽"
```

Omit `--text` for the Russian alphabet, digits and punctuation. Exit codes are 0 for pass, 1 for a failed check and 2 for invalid input or a check that could not run. Inspect the rendered page for font fallback, gradients, images and interactive states.

Run the tests with `python3 -m unittest discover -s tests -v`. [Share feedback](https://github.com/Meta1rus/design-studio/issues/new/choose) with a short prompt, a redacted screenshot and the result you expected.
