#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
token 监视器 - 入口文件
"""
import sys
import os

# 添加项目路径
if getattr(sys, 'frozen', False):
    # 打包后的环境
    app_path = sys._MEIPASS
    sys.path.insert(0, app_path)
else:
    # 开发环境
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from ui.main_window import MainWindow
from ui.tray_icon import FloatingWidget


def main():
    app = QApplication(sys.argv)

    # 设置应用信息
    app.setApplicationName("token 监视器")
    app.setOrganizationName("AI Tools")

    # 设置字体
    app.setFont(QFont("-apple-system", 14))

    # 创建主窗口
    window = MainWindow()
    window.show()

    # 创建托盘图标
    tray = FloatingWidget(window)
    tray.show()

    # 不关闭窗口时不退出应用，只隐藏
    app.setQuitOnLastWindowClosed(False)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()