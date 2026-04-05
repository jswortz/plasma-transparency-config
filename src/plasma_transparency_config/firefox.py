"""Firefox transparency configuration via userChrome.css."""

import os
from pathlib import Path
from typing import Optional
import glob


def find_firefox_profile() -> Optional[Path]:
    """Find the default Firefox profile directory (native or Flatpak)."""
    # Check locations in order of preference
    locations = [
        Path.home() / ".mozilla" / "firefox",  # Native
        Path.home() / ".var/app/org.mozilla.firefox/.mozilla/firefox",  # Flatpak
        Path.home() / ".var/app/org.mozilla.Firefox/.mozilla/firefox",  # Flatpak alt
    ]

    for mozilla_dir in locations:
        if mozilla_dir.exists():
            # Prefer .default-release over .default
            profiles = list(mozilla_dir.glob("*.default-release"))
            if not profiles:
                profiles = list(mozilla_dir.glob("*.default*"))
            if profiles:
                return profiles[0]

    return None


def ensure_chrome_dir(profile_path: Path) -> Path:
    """Ensure the chrome directory exists in the Firefox profile."""
    chrome_dir = profile_path / "chrome"
    chrome_dir.mkdir(exist_ok=True)
    return chrome_dir


def generate_userchrome_css(
    toolbar_opacity: float = 0.85,
    sidebar_opacity: float = 0.9,
    tab_bar_opacity: float = 0.85,
    urlbar_opacity: float = 0.9,
    enable_blur: bool = True,
) -> str:
    """Generate userChrome.css content for Firefox transparency."""
    blur_filter = "blur(20px)" if enable_blur else "none"

    return f"""/* Plasma Transparency Config - Auto-generated */
/* Enable userChrome.css: about:config -> toolkit.legacyUserProfileCustomizations.stylesheets = true */

:root {{
  --toolbar-opacity: {toolbar_opacity};
  --sidebar-opacity: {sidebar_opacity};
  --tab-bar-opacity: {tab_bar_opacity};
  --urlbar-opacity: {urlbar_opacity};
}}

/* Main toolbar background */
#navigator-toolbox {{
  background: transparent !important;
}}

#nav-bar {{
  background: rgba(30, 30, 30, var(--toolbar-opacity)) !important;
  backdrop-filter: {blur_filter} !important;
}}

/* Tab bar */
#titlebar, #TabsToolbar {{
  background: rgba(25, 25, 25, var(--tab-bar-opacity)) !important;
  backdrop-filter: {blur_filter} !important;
}}

.tab-background {{
  background: transparent !important;
}}

.tab-background[selected="true"] {{
  background: rgba(60, 60, 60, 0.6) !important;
}}

/* URL bar */
#urlbar-background {{
  background: rgba(40, 40, 40, var(--urlbar-opacity)) !important;
  backdrop-filter: {blur_filter} !important;
}}

#urlbar[focused="true"] > #urlbar-background {{
  background: rgba(50, 50, 50, var(--urlbar-opacity)) !important;
}}

/* Sidebar */
#sidebar-box {{
  background: rgba(25, 25, 25, var(--sidebar-opacity)) !important;
  backdrop-filter: {blur_filter} !important;
}}

#sidebar {{
  background: transparent !important;
}}

/* Bookmarks toolbar */
#PersonalToolbar {{
  background: rgba(30, 30, 30, var(--toolbar-opacity)) !important;
  backdrop-filter: {blur_filter} !important;
}}

/* Menu popups - keep readable */
menupopup, panel {{
  background: rgba(40, 40, 40, 0.95) !important;
  backdrop-filter: blur(10px) !important;
}}

/* Findbar */
findbar {{
  background: rgba(35, 35, 35, var(--toolbar-opacity)) !important;
  backdrop-filter: {blur_filter} !important;
}}
"""


def apply_firefox_transparency(
    toolbar_opacity: float = 0.85,
    sidebar_opacity: float = 0.9,
    tab_bar_opacity: float = 0.85,
    urlbar_opacity: float = 0.9,
    enable_blur: bool = True,
) -> bool:
    """Apply transparency settings to Firefox."""
    profile = find_firefox_profile()
    if not profile:
        return False

    chrome_dir = ensure_chrome_dir(profile)
    css_content = generate_userchrome_css(
        toolbar_opacity, sidebar_opacity, tab_bar_opacity, urlbar_opacity, enable_blur
    )

    userchrome_path = chrome_dir / "userChrome.css"
    userchrome_path.write_text(css_content)
    return True


def remove_firefox_transparency() -> bool:
    """Remove transparency settings from Firefox."""
    profile = find_firefox_profile()
    if not profile:
        return False

    userchrome_path = profile / "chrome" / "userChrome.css"
    if userchrome_path.exists():
        userchrome_path.unlink()
    return True


def get_current_settings() -> Optional[dict]:
    """Read current transparency settings from userChrome.css."""
    profile = find_firefox_profile()
    if not profile:
        return None

    userchrome_path = profile / "chrome" / "userChrome.css"
    if not userchrome_path.exists():
        return None

    content = userchrome_path.read_text()
    settings = {
        "toolbar_opacity": 0.85,
        "sidebar_opacity": 0.9,
        "tab_bar_opacity": 0.85,
        "urlbar_opacity": 0.9,
        "enable_blur": "blur(" in content,
    }

    # Parse existing values
    import re
    for key in ["toolbar-opacity", "sidebar-opacity", "tab-bar-opacity", "urlbar-opacity"]:
        match = re.search(rf"--{key}:\s*([\d.]+)", content)
        if match:
            py_key = key.replace("-", "_")
            settings[py_key] = float(match.group(1))

    return settings
