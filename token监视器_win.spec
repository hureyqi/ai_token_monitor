# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all, collect_submodules, collect_data_files
import sys
import os

datas = [('src', '.')]
binaries = []
hiddenimports = []

# 收集所有必要的依赖
tmp_ret = collect_all('pyqtgraph')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]

tmp_ret = collect_all('numpy')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]

tmp_ret = collect_all('mitmproxy')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]

tmp_ret = collect_all('PyQt6')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]

# 尝试收集 jaraco 相关的所有内容 - 使用更简单的方法
try:
    # 先收集 jaraco 的子模块
    hiddenimports += ['jaraco', 'jaraco.classes', 'jaraco.collections', 
                      'jaraco.functools', 'jaraco.text', 'jaraco.ui', 'jaraco.windows']
    
    # 收集 jaraco 的数据文件
    try:
        jaraco_datas = collect_data_files('jaraco')
        datas += jaraco_datas
    except:
        pass
    
    # 手动查找 jaraco 的安装位置并收集
    try:
        import jaraco
        jaraco_path = os.path.dirname(jaraco.__file__)
        parent_dir = os.path.dirname(jaraco_path)
        
        # 添加整个 jaraco 目录
        if os.path.exists(os.path.join(parent_dir, 'jaraco')):
            datas.append((os.path.join(parent_dir, 'jaraco'), 'jaraco'))
    except:
        pass
    
    # 尝试直接收集
    try:
        tmp_ret = collect_all('jaraco')
        datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
    except:
        pass
except Exception as e:
    print(f"Warning: Could not collect jaraco modules: {e}")

# 添加其他可能缺失的模块
hiddenimports += [
    'pkg_resources',
    'pkg_resources.py2_warn',
    'pkg_resources._vendor',
    'pkg_resources._vendor.packaging',
    'pkg_resources._vendor.packaging.version',
    'pkg_resources._vendor.packaging.specifiers',
    'pkg_resources._vendor.packaging.requirements',
    'importlib.metadata',
    'importlib_resources',
    'backports.entry_points',
    'backports.entry_points.selectable',
    # 添加 mitmproxy 相关的额外模块
    'mitmproxy.addons',
    'mitmproxy.net',
    'mitmproxy.platform',
]


a = Analysis(
    ['src/main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='token监视器',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='token监视器',
)
