#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI样式定义
"""
from PyQt6.QtGui import QColor, QPalette


class DarkThemeColors:
    """深色主题配色"""
    BG_PRIMARY = QColor(30, 30, 35)
    BG_SECONDARY = QColor(40, 40, 45)
    BG_TERTIARY = QColor(50, 50, 55)
    TEXT_PRIMARY = QColor(220, 220, 220)
    TEXT_SECONDARY = QColor(150, 150, 150)
    ACCENT_BLUE = QColor(61, 174, 233)
    ACCENT_LIGHT_BLUE = QColor(100, 200, 255)
    DANGER = QColor(239, 83, 80)
    WARNING = QColor(255, 179, 0)
    SUCCESS = QColor(76, 175, 80)
    BORDER = QColor(60, 60, 65)


def get_dark_palette() -> QPalette:
    """获取深色主题调色板"""
    palette = QPalette()

    palette.setColor(QPalette.ColorRole.Window, DarkThemeColors.BG_PRIMARY)
    palette.setColor(QPalette.ColorRole.WindowText, DarkThemeColors.TEXT_PRIMARY)
    palette.setColor(QPalette.ColorRole.Base, DarkThemeColors.BG_SECONDARY)
    palette.setColor(QPalette.ColorRole.AlternateBase, DarkThemeColors.BG_TERTIARY)
    palette.setColor(QPalette.ColorRole.ToolTipBase, DarkThemeColors.BG_SECONDARY)
    palette.setColor(QPalette.ColorRole.ToolTipText, DarkThemeColors.TEXT_PRIMARY)
    palette.setColor(QPalette.ColorRole.Text, DarkThemeColors.TEXT_PRIMARY)
    palette.setColor(QPalette.ColorRole.Button, DarkThemeColors.BG_TERTIARY)
    palette.setColor(QPalette.ColorRole.ButtonText, DarkThemeColors.TEXT_PRIMARY)
    palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 255, 255))
    palette.setColor(QPalette.ColorRole.Link, DarkThemeColors.ACCENT_BLUE)
    palette.setColor(QPalette.ColorRole.Highlight, DarkThemeColors.ACCENT_BLUE)
    palette.setColor(QPalette.ColorRole.HighlightedText, DarkThemeColors.TEXT_PRIMARY)

    return palette


def get_dark_stylesheet() -> str:
    """获取深色主题样式表"""
    return f"""
    QMainWindow, QWidget {{
        background-color: {DarkThemeColors.BG_PRIMARY.name()};
        color: {DarkThemeColors.TEXT_PRIMARY.name()};
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        font-size: 14px;
    }}

    QWidget {{
        border: none;
    }}

    QPushButton {{
        background-color: {DarkThemeColors.BG_TERTIARY.name()};
        border: 1px solid {DarkThemeColors.BORDER.name()};
        border-radius: 6px;
        padding: 8px 16px;
        color: {DarkThemeColors.TEXT_PRIMARY.name()};
        font-weight: 500;
    }}

    QPushButton:hover {{
        background-color: {DarkThemeColors.ACCENT_BLUE.name()};
        border-color: {DarkThemeColors.ACCENT_BLUE.name()};
    }}

    QPushButton:pressed {{
        background-color: {DarkThemeColors.ACCENT_LIGHT_BLUE.name()};
    }}

    QPushButton:checked {{
        background-color: {DarkThemeColors.ACCENT_BLUE.name()};
        border-color: {DarkThemeColors.ACCENT_BLUE.name()};
    }}

    QLineEdit, QTextEdit, QPlainTextEdit {{
        background-color: {DarkThemeColors.BG_SECONDARY.name()};
        border: 1px solid {DarkThemeColors.BORDER.name()};
        border-radius: 4px;
        padding: 6px 8px;
        color: {DarkThemeColors.TEXT_PRIMARY.name()};
        selection-background-color: {DarkThemeColors.ACCENT_BLUE.name()};
    }}

    QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
        border: 1px solid {DarkThemeColors.ACCENT_BLUE.name()};
    }}

    QComboBox {{
        background-color: {DarkThemeColors.BG_SECONDARY.name()};
        border: 1px solid {DarkThemeColors.BORDER.name()};
        border-radius: 4px;
        padding: 6px 8px;
        color: {DarkThemeColors.TEXT_PRIMARY.name()};
    }}

    QComboBox:hover {{
        border-color: {DarkThemeColors.ACCENT_BLUE.name()};
    }}

    QComboBox::drop-down {{
        border: none;
        width: 20px;
    }}

    QComboBox::down-arrow {{
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 5px solid {DarkThemeColors.TEXT_PRIMARY.name()};
    }}

    QComboBox QAbstractItemView {{
        background-color: {DarkThemeColors.BG_SECONDARY.name()};
        border: 1px solid {DarkThemeColors.BORDER.name()};
        selection-background-color: {DarkThemeColors.ACCENT_BLUE.name()};
        color: {DarkThemeColors.TEXT_PRIMARY.name()};
        padding: 4px;
    }}

    QTabWidget::pane {{
        border: 1px solid {DarkThemeColors.BORDER.name()};
        border-radius: 6px;
        background-color: {DarkThemeColors.BG_SECONDARY.name()};
    }}

    QTabBar::tab {{
        background-color: {DarkThemeColors.BG_TERTIARY.name()};
        border: 1px solid {DarkThemeColors.BORDER.name()};
        border-bottom: none;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        padding: 8px 16px;
        margin-right: 2px;
        color: {DarkThemeColors.TEXT_SECONDARY.name()};
    }}

    QTabBar::tab:selected {{
        background-color: {DarkThemeColors.BG_SECONDARY.name()};
        color: {DarkThemeColors.ACCENT_BLUE.name()};
        border-bottom: 2px solid {DarkThemeColors.ACCENT_BLUE.name()};
    }}

    QTabBar::tab:hover:!selected {{
        background-color: {DarkThemeColors.BG_SECONDARY.name()};
    }}

    QTableWidget {{
        background-color: {DarkThemeColors.BG_SECONDARY.name()};
        border: 1px solid {DarkThemeColors.BORDER.name()};
        gridline-color: {DarkThemeColors.BORDER.name()};
        selection-background-color: {DarkThemeColors.ACCENT_BLUE.name()};
        selection-color: {DarkThemeColors.TEXT_PRIMARY.name()};
    }}

    QTableWidget::item {{
        padding: 6px;
        border: none;
    }}

    QHeaderView::section {{
        background-color: {DarkThemeColors.BG_TERTIARY.name()};
        color: {DarkThemeColors.TEXT_PRIMARY.name()};
        padding: 8px;
        border: none;
        border-right: 1px solid {DarkThemeColors.BORDER.name()};
        border-bottom: 1px solid {DarkThemeColors.BORDER.name()};
        font-weight: 600;
    }}

    QScrollBar:vertical {{
        background-color: {DarkThemeColors.BG_SECONDARY.name()};
        width: 12px;
        border-radius: 6px;
    }}

    QScrollBar::handle:vertical {{
        background-color: {DarkThemeColors.BG_TERTIARY.name()};
        min-height: 30px;
        border-radius: 6px;
        margin: 2px;
    }}

    QScrollBar::handle:vertical:hover {{
        background-color: {DarkThemeColors.ACCENT_BLUE.name()};
    }}

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}

    QScrollBar:horizontal {{
        background-color: {DarkThemeColors.BG_SECONDARY.name()};
        height: 12px;
        border-radius: 6px;
    }}

    QScrollBar::handle:horizontal {{
        background-color: {DarkThemeColors.BG_TERTIARY.name()};
        min-width: 30px;
        border-radius: 6px;
        margin: 2px;
    }}

    QScrollBar::handle:horizontal:hover {{
        background-color: {DarkThemeColors.ACCENT_BLUE.name()};
    }}

    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}

    QGroupBox {{
        border: 1px solid {DarkThemeColors.BORDER.name()};
        border-radius: 6px;
        margin-top: 12px;
        padding-top: 12px;
        color: {DarkThemeColors.TEXT_PRIMARY.name()};
        font-weight: 600;
    }}

    QGroupBox::title {{
        subcontrol-origin: margin;
        left: 12px;
        padding: 0 6px;
    }}

    QCheckBox {{
        spacing: 8px;
        color: {DarkThemeColors.TEXT_PRIMARY.name()};
    }}

    QCheckBox::indicator {{
        width: 18px;
        height: 18px;
        border: 1px solid {DarkThemeColors.BORDER.name()};
        border-radius: 4px;
        background-color: {DarkThemeColors.BG_SECONDARY.name()};
    }}

    QCheckBox::indicator:hover {{
        border-color: {DarkThemeColors.ACCENT_BLUE.name()};
    }}

    QCheckBox::indicator:checked {{
        background-color: {DarkThemeColors.ACCENT_BLUE.name()};
        border-color: {DarkThemeColors.ACCENT_BLUE.name()};
    }}

    QSpinBox {{
        background-color: {DarkThemeColors.BG_SECONDARY.name()};
        border: 1px solid {DarkThemeColors.BORDER.name()};
        border-radius: 4px;
        padding: 6px 8px;
        color: {DarkThemeColors.TEXT_PRIMARY.name()};
    }}

    QSpinBox:focus {{
        border-color: {DarkThemeColors.ACCENT_BLUE.name()};
    }}

    QSpinBox::up-button, QSpinBox::down-button {{
        width: 20px;
        background-color: {DarkThemeColors.BG_TERTIARY.name()};
        border: none;
    }}

    QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
        background-color: {DarkThemeColors.ACCENT_BLUE.name()};
    }}

    QProgressBar {{
        background-color: {DarkThemeColors.BG_TERTIARY.name()};
        border: none;
        border-radius: 4px;
        height: 8px;
        text-align: center;
    }}

    QProgressBar::chunk {{
        background-color: {DarkThemeColors.ACCENT_BLUE.name()};
        border-radius: 4px;
    }}

    QMenu {{
        background-color: {DarkThemeColors.BG_SECONDARY.name()};
        border: 1px solid {DarkThemeColors.BORDER.name()};
        border-radius: 6px;
        padding: 4px;
    }}

    QMenu::item {{
        padding: 6px 24px;
        border-radius: 4px;
    }}

    QMenu::item:selected {{
        background-color: {DarkThemeColors.ACCENT_BLUE.name()};
    }}

    QMenu::separator {{
        height: 1px;
        background-color: {DarkThemeColors.BORDER.name()};
        margin: 4px 8px;
    }}

    QToolBar {{
        background-color: {DarkThemeColors.BG_SECONDARY.name()};
        border: none;
        border-bottom: 1px solid {DarkThemeColors.BORDER.name()};
        spacing: 4px;
    }}

    QToolButton {{
        background-color: transparent;
        border: none;
        border-radius: 4px;
        padding: 6px;
    }}

    QToolButton:hover {{
        background-color: {DarkThemeColors.BG_TERTIARY.name()};
    }}

    QToolButton:pressed {{
        background-color: {DarkThemeColors.ACCENT_BLUE.name()};
    }}
    """
