#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
菜单栏托盘图标
"""
import sys
import os

from PyQt6.QtWidgets import QSystemTrayIcon, QMenu
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import QTimer, Qt

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.storage import StorageManager


class FloatingWidget(QSystemTrayIcon):
    """悬浮窗口/托盘图标"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.storage = StorageManager()

        # 创建菜单
        self.menu = QMenu()

        self.show_action = QAction("显示主窗口")
        self.show_action.triggered.connect(self._show_main_window)
        self.menu.addAction(self.show_action)

        self.menu.addSeparator()

        self.quit_action = QAction("退出")
        self.quit_action.triggered.connect(self._quit)
        self.menu.addAction(self.quit_action)

        self.setContextMenu(self.menu)

        # 设置图标 - 使用简单的方式创建图标
        self._set_tray_icon()

        # 定时器更新tooltip
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_tooltip)
        self.timer.start(5000)

        self._update_tooltip()

    def _set_tray_icon(self):
        """设置托盘图标"""
        try:
            from PyQt6.QtGui import QPainter, QPixmap, QColor, QPen

            pixmap = QPixmap(32, 32)
            pixmap.fill(Qt.GlobalColor.transparent)

            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)

            # 绘制圆角矩形背景
            painter.setBrush(QColor(30, 30, 35))
            painter.setPen(QColor(200, 200, 200))
            painter.drawRoundedRect(4, 4, 24, 24, 6, 6)

            # 绘制蓝色折线图
            painter.setPen(QPen(QColor(61, 174, 233), 2))
            points = [
                (6, 24),
                (10, 18),
                (14, 20),
                (18, 14),
                (22, 16),
                (26, 10)
            ]
            for i in range(len(points) - 1):
                painter.drawLine(points[i][0], points[i][1], points[i+1][0], points[i+1][1])

            painter.end()

            self.setIcon(QIcon(pixmap))
        except Exception:
            # 如果图标创建失败，使用默认
            pass

    def _update_tooltip(self):
        """更新tooltip"""
        stats = self.storage.get_statistics("day")
        total_tokens = sum(r.total_tokens for r in self.storage.get_records())

        tooltip = f"📊 AI Token 监控\n"
        tooltip += f"今日用量: {stats['total_tokens']:,}\n"
        tooltip += f"今日请求: {stats['request_count']:,}\n"
        tooltip += f"今日费用: ${stats['cost']:.4f}\n"
        tooltip += f"累计用量: {total_tokens:,}"

        self.setToolTip(tooltip)

    def _show_main_window(self):
        """显示主窗口"""
        if self.parent():
            self.parent().show()
            self.parent().raise_()
            self.parent().activateWindow()

    def _quit(self):
        """退出"""
        from PyQt6.QtWidgets import QApplication
        QApplication.quit()
