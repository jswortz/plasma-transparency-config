"""Main KDE Transparency Config application."""

import sys
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QSlider, QCheckBox, QPushButton, QGroupBox,
    QListWidget, QListWidgetItem, QLineEdit, QMessageBox, QFrame,
    QSpinBox, QDoubleSpinBox, QFormLayout, QScrollArea, QSizePolicy
)
from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtGui import QIcon, QPalette, QColor

from . import firefox, plasma


class OpacitySlider(QWidget):
    """Custom opacity slider with label and value display."""

    def __init__(self, label: str, initial: float = 0.85, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.label = QLabel(label)
        self.label.setMinimumWidth(120)

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setMinimum(0)
        self.slider.setMaximum(100)
        self.slider.setValue(int(initial * 100))
        self.slider.valueChanged.connect(self._update_value_label)

        self.value_label = QLabel(f"{int(initial * 100)}%")
        self.value_label.setMinimumWidth(45)

        layout.addWidget(self.label)
        layout.addWidget(self.slider, 1)
        layout.addWidget(self.value_label)

    def _update_value_label(self, value: int):
        self.value_label.setText(f"{value}%")

    def value(self) -> float:
        return self.slider.value() / 100

    def setValue(self, value: float):
        self.slider.setValue(int(value * 100))


class FirefoxTab(QWidget):
    """Firefox transparency configuration tab."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)

        # Status
        profile = firefox.find_firefox_profile()
        status_text = f"Profile: {profile.name}" if profile else "No Firefox profile found"
        status = QLabel(status_text)
        status.setStyleSheet("color: green;" if profile else "color: red;")
        layout.addWidget(status)

        # Opacity controls
        opacity_group = QGroupBox("Opacity Settings")
        opacity_layout = QVBoxLayout(opacity_group)

        self.toolbar_slider = OpacitySlider("Toolbar:", 0.85)
        self.tabbar_slider = OpacitySlider("Tab Bar:", 0.85)
        self.urlbar_slider = OpacitySlider("URL Bar:", 0.90)
        self.sidebar_slider = OpacitySlider("Sidebar:", 0.90)

        opacity_layout.addWidget(self.toolbar_slider)
        opacity_layout.addWidget(self.tabbar_slider)
        opacity_layout.addWidget(self.urlbar_slider)
        opacity_layout.addWidget(self.sidebar_slider)

        layout.addWidget(opacity_group)

        # Blur toggle
        self.blur_checkbox = QCheckBox("Enable backdrop blur effect")
        self.blur_checkbox.setChecked(True)
        layout.addWidget(self.blur_checkbox)

        # Info label
        info = QLabel(
            "Note: Enable userChrome.css in Firefox:\n"
            "about:config -> toolkit.legacyUserProfileCustomizations.stylesheets = true\n"
            "Restart Firefox after applying changes."
        )
        info.setStyleSheet("color: gray; font-size: 11px;")
        info.setWordWrap(True)
        layout.addWidget(info)

        # Buttons
        btn_layout = QHBoxLayout()
        apply_btn = QPushButton("Apply")
        apply_btn.clicked.connect(self.apply_settings)
        remove_btn = QPushButton("Remove")
        remove_btn.clicked.connect(self.remove_settings)
        btn_layout.addWidget(apply_btn)
        btn_layout.addWidget(remove_btn)
        layout.addLayout(btn_layout)

        layout.addStretch()

        # Load current settings
        self._load_current()

    def _load_current(self):
        settings = firefox.get_current_settings()
        if settings:
            self.toolbar_slider.setValue(settings["toolbar_opacity"])
            self.tabbar_slider.setValue(settings["tab_bar_opacity"])
            self.urlbar_slider.setValue(settings["urlbar_opacity"])
            self.sidebar_slider.setValue(settings["sidebar_opacity"])
            self.blur_checkbox.setChecked(settings["enable_blur"])

    def apply_settings(self):
        success = firefox.apply_firefox_transparency(
            toolbar_opacity=self.toolbar_slider.value(),
            tab_bar_opacity=self.tabbar_slider.value(),
            urlbar_opacity=self.urlbar_slider.value(),
            sidebar_opacity=self.sidebar_slider.value(),
            enable_blur=self.blur_checkbox.isChecked(),
        )
        if success:
            QMessageBox.information(self, "Success", "Firefox transparency applied!\nRestart Firefox to see changes.")
        else:
            QMessageBox.warning(self, "Error", "Could not find Firefox profile.")

    def remove_settings(self):
        success = firefox.remove_firefox_transparency()
        if success:
            QMessageBox.information(self, "Success", "Firefox transparency removed.\nRestart Firefox to see changes.")
        else:
            QMessageBox.warning(self, "Error", "Could not remove settings.")


class WindowRulesTab(QWidget):
    """KWin window rules for transparency."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)

        # Current rules list
        rules_group = QGroupBox("Active Window Rules")
        rules_layout = QVBoxLayout(rules_group)

        self.rules_list = QListWidget()
        self.rules_list.setAlternatingRowColors(True)
        rules_layout.addWidget(self.rules_list)

        # Buttons for list
        list_btns = QHBoxLayout()
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.load_rules)
        delete_btn = QPushButton("Delete Selected")
        delete_btn.clicked.connect(self.delete_selected)
        list_btns.addWidget(refresh_btn)
        list_btns.addWidget(delete_btn)
        rules_layout.addLayout(list_btns)

        layout.addWidget(rules_group)

        # Add new rule
        add_group = QGroupBox("Add New Rule")
        add_layout = QFormLayout(add_group)

        self.class_input = QLineEdit()
        self.class_input.setPlaceholderText("e.g., firefox, konsole, dolphin")
        add_layout.addRow("Window Class:", self.class_input)

        self.desc_input = QLineEdit()
        self.desc_input.setPlaceholderText("Optional description")
        add_layout.addRow("Description:", self.desc_input)

        self.opacity_slider = OpacitySlider("Opacity:", 0.90)
        add_layout.addRow(self.opacity_slider)

        add_btn = QPushButton("Add Rule")
        add_btn.clicked.connect(self.add_rule)
        add_layout.addRow(add_btn)

        layout.addWidget(add_group)

        # Quick presets
        presets_group = QGroupBox("Quick Presets")
        presets_layout = QHBoxLayout(presets_group)

        for name, wclass, opacity in [
            ("Firefox 90%", "firefox", 0.90),
            ("Konsole 85%", "konsole", 0.85),
            ("Dolphin 95%", "dolphin", 0.95),
        ]:
            btn = QPushButton(name)
            btn.clicked.connect(lambda checked, w=wclass, o=opacity: self._quick_add(w, o))
            presets_layout.addWidget(btn)

        layout.addWidget(presets_group)

        layout.addStretch()
        self.load_rules()

    def load_rules(self):
        self.rules_list.clear()
        for rule in plasma.get_kwin_rules():
            item = QListWidgetItem(
                f"{rule['wmclass']} - {int(rule['opacity']*100)}% ({rule['description']})"
            )
            item.setData(Qt.ItemDataRole.UserRole, rule['wmclass'])
            self.rules_list.addItem(item)

    def delete_selected(self):
        item = self.rules_list.currentItem()
        if item:
            wmclass = item.data(Qt.ItemDataRole.UserRole)
            plasma.remove_kwin_rule(wmclass)
            self.load_rules()

    def add_rule(self):
        wmclass = self.class_input.text().strip()
        if not wmclass:
            QMessageBox.warning(self, "Error", "Window class is required.")
            return

        plasma.create_kwin_rule(
            wmclass,
            self.opacity_slider.value(),
            self.desc_input.text().strip()
        )
        self.class_input.clear()
        self.desc_input.clear()
        self.load_rules()
        QMessageBox.information(self, "Success", f"Rule added for {wmclass}")

    def _quick_add(self, wmclass: str, opacity: float):
        plasma.create_kwin_rule(wmclass, opacity, f"Transparency preset")
        self.load_rules()


class PlasmaWidgetsTab(QWidget):
    """Plasma desktop widget transparency settings."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)

        # Panel opacity
        panel_group = QGroupBox("Panel Settings")
        panel_layout = QVBoxLayout(panel_group)

        self.panel_slider = OpacitySlider("Panel Opacity:", 0.80)
        panel_layout.addWidget(self.panel_slider)

        panel_btn = QPushButton("Apply Panel Opacity")
        panel_btn.clicked.connect(self.apply_panel)
        panel_layout.addWidget(panel_btn)

        layout.addWidget(panel_group)

        # Blur settings
        blur_group = QGroupBox("Desktop Effects")
        blur_layout = QVBoxLayout(blur_group)

        self.blur_checkbox = QCheckBox("Enable blur behind windows and widgets")
        self.blur_checkbox.setChecked(True)
        blur_layout.addWidget(self.blur_checkbox)

        blur_btn = QPushButton("Apply Blur Setting")
        blur_btn.clicked.connect(self.apply_blur)
        blur_layout.addWidget(blur_btn)

        layout.addWidget(blur_group)

        # Info
        info = QLabel(
            "Panel opacity changes may require logging out and back in.\n"
            "You can also edit panel transparency by right-clicking the panel -> Edit Panel."
        )
        info.setStyleSheet("color: gray; font-size: 11px;")
        info.setWordWrap(True)
        layout.addWidget(info)

        layout.addStretch()

    def apply_panel(self):
        success = plasma.set_panel_opacity(self.panel_slider.value())
        if success:
            QMessageBox.information(self, "Success", "Panel opacity updated.\nMay require re-login to take full effect.")
        else:
            QMessageBox.warning(self, "Error", "Could not update panel opacity.")

    def apply_blur(self):
        success = plasma.set_widget_blur(self.blur_checkbox.isChecked())
        if success:
            QMessageBox.information(self, "Success", "Blur setting updated.")
        else:
            QMessageBox.warning(self, "Error", "Could not update blur setting.")


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Plasma Transparency Config")
        self.setMinimumSize(500, 450)

        # Central widget with tabs
        tabs = QTabWidget()
        tabs.addTab(FirefoxTab(), "Firefox")
        tabs.addTab(WindowRulesTab(), "Window Rules")
        tabs.addTab(PlasmaWidgetsTab(), "Plasma Widgets")

        self.setCentralWidget(tabs)

        # Restore geometry
        self.settings = QSettings("PlasmaTransparencyConfig", "MainWindow")
        geometry = self.settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)

    def closeEvent(self, event):
        self.settings.setValue("geometry", self.saveGeometry())
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Plasma Transparency Config")
    app.setOrganizationName("PlasmaTransparencyConfig")

    # Use system style (should pick up Breeze on KDE)
    app.setStyle("Fusion")  # Fallback, KDE usually overrides

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
