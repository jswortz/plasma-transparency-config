"""KDE Plasma widget and window transparency configuration."""

import json
import subprocess
from pathlib import Path
from typing import Optional
import configparser


def get_plasma_config_dir() -> Path:
    """Get the KDE Plasma config directory."""
    return Path.home() / ".config"


def set_panel_opacity(opacity: float) -> bool:
    """Set Plasma panel opacity using plasma-apply-desktoptheme workaround."""
    # Plasma panels use the desktop theme's opacity
    # We can modify the panel's config directly
    config_path = get_plasma_config_dir() / "plasmashellrc"

    # Use kwriteconfig6 if available
    try:
        subprocess.run(
            ["kwriteconfig6", "--file", str(config_path),
             "--group", "PlasmaViews", "--group", "Panel 2",
             "--key", "panelOpacity", str(int(opacity * 100))],
            check=True, capture_output=True
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def set_widget_blur(enabled: bool) -> bool:
    """Enable/disable blur behind Plasma widgets."""
    config_path = get_plasma_config_dir() / "kwinrc"

    try:
        subprocess.run(
            ["kwriteconfig6", "--file", str(config_path),
             "--group", "Plugins", "--key", "blurEnabled",
             "true" if enabled else "false"],
            check=True, capture_output=True
        )
        # Reload kwin
        subprocess.run(["qdbus6", "org.kde.KWin", "/KWin", "reconfigure"],
                       capture_output=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def create_kwin_rule(
    window_class: str,
    opacity: float,
    description: str = ""
) -> bool:
    """Create a KWin window rule for transparency."""
    config_path = get_plasma_config_dir() / "kwinrulesrc"

    config = configparser.ConfigParser()
    config.optionxform = str  # Preserve case

    if config_path.exists():
        config.read(config_path)

    # Find next rule number
    existing_rules = [s for s in config.sections() if s.isdigit()]
    next_num = max([int(s) for s in existing_rules], default=0) + 1

    section = str(next_num)
    config[section] = {
        "Description": description or f"Transparency for {window_class}",
        "opacityactive": str(int(opacity * 100)),
        "opacityactiverule": "2",  # Force
        "opacityinactive": str(int(opacity * 100)),
        "opacityinactiverule": "2",
        "wmclass": window_class,
        "wmclassmatch": "1",  # Exact match
    }

    # Update count in General section
    if "General" not in config:
        config["General"] = {}
    config["General"]["count"] = str(next_num)

    with open(config_path, "w") as f:
        config.write(f, space_around_delimiters=False)

    # Reload kwin rules
    try:
        subprocess.run(["qdbus6", "org.kde.KWin", "/KWin", "reconfigure"],
                       capture_output=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def remove_kwin_rule(window_class: str) -> bool:
    """Remove a KWin window rule by window class."""
    config_path = get_plasma_config_dir() / "kwinrulesrc"

    if not config_path.exists():
        return False

    config = configparser.ConfigParser()
    config.optionxform = str
    config.read(config_path)

    removed = False
    for section in list(config.sections()):
        if section.isdigit() and config.get(section, "wmclass", fallback="") == window_class:
            config.remove_section(section)
            removed = True

    if removed:
        with open(config_path, "w") as f:
            config.write(f, space_around_delimiters=False)

        subprocess.run(["qdbus6", "org.kde.KWin", "/KWin", "reconfigure"],
                       capture_output=True)

    return removed


def get_kwin_rules() -> list[dict]:
    """Get all KWin transparency rules."""
    config_path = get_plasma_config_dir() / "kwinrulesrc"

    if not config_path.exists():
        return []

    config = configparser.ConfigParser()
    config.optionxform = str
    config.read(config_path)

    rules = []
    for section in config.sections():
        if not section.isdigit():
            continue

        opacity = config.get(section, "opacityactive", fallback="100")
        rules.append({
            "id": section,
            "description": config.get(section, "Description", fallback=""),
            "wmclass": config.get(section, "wmclass", fallback=""),
            "opacity": int(opacity) / 100,
        })

    return rules


def get_desktop_theme_colors() -> dict:
    """Get current desktop theme colors for preview."""
    try:
        result = subprocess.run(
            ["kreadconfig6", "--file", "kdeglobals", "--group", "Colors:Window", "--key", "BackgroundNormal"],
            capture_output=True, text=True
        )
        bg = result.stdout.strip() or "30,30,30"
        return {"background": [int(x) for x in bg.split(",")[:3]]}
    except (subprocess.CalledProcessError, FileNotFoundError):
        return {"background": [30, 30, 30]}
