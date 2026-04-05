# Plasma Transparency Config

A KDE Plasma application for configuring transparency effects on Firefox and desktop widgets.

## Features

- **Firefox Transparency**: Configure toolbar, tab bar, URL bar, and sidebar opacity with backdrop blur
- **Window Rules**: Create KWin rules to set per-application transparency
- **Plasma Widgets**: Configure panel opacity and blur effects

## Installation

```bash
# Install with uv
uv pip install -e .

# Or install globally
uv tool install .
```

## Usage

```bash
# Run the GUI
plasma-transparency-config
```

Or find "Plasma Transparency Config" in your application menu under Settings.

## Firefox Setup

After applying Firefox transparency settings, you must enable userChrome.css:

1. Open Firefox and go to `about:config`
2. Search for `toolkit.legacyUserProfileCustomizations.stylesheets`
3. Set it to `true`
4. Restart Firefox

## Desktop Integration

To add to your application menu:

```bash
cp plasma-transparency-config.desktop ~/.local/share/applications/
```

## Requirements

- KDE Plasma 6
- Python 3.14+
- PyQt6
- Firefox (for Firefox transparency features)

## License

MIT
