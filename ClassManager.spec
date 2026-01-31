# -*- mode: python ; coding: utf-8 -*-

# =============================================================================
# PyInstaller 打包配置文件
# 用于将 ClassManager 应用程序打包为可执行文件
# =============================================================================

# -----------------------------------------------------------------------------
# 基本配置
# -----------------------------------------------------------------------------
# 应用程序名称
name = 'ClassManager'

# 是否显示控制台窗口（False表示不显示，适用于GUI应用）
console = False

# 是否使用单文件模式（False表示使用目录模式，推荐使用目录模式）
onefile = False

# 是否使用UPX压缩（可选，可以减小体积但会增加打包时间）
upx = False

# -----------------------------------------------------------------------------
# 路径配置
# -----------------------------------------------------------------------------
# 打包输出目录
distpath = 'dist'

# 构建工作目录
workpath = 'build'

# 应用程序图标
icon = 'resources/icon.ico'

# -----------------------------------------------------------------------------
# 入口脚本
# -----------------------------------------------------------------------------
# 主程序入口文件
script = 'main.py'

# -----------------------------------------------------------------------------
# 数据文件收集
# -----------------------------------------------------------------------------
# 收集 data/ 目录下的所有文件到打包后的 data/ 目录
datas = [
    ('data', 'data'),
]

# -----------------------------------------------------------------------------
# 隐藏导入配置
# -----------------------------------------------------------------------------
# 显式导入所有使用的第三方库，确保它们被正确打包
hiddenimports = [
    # PyQt6 相关模块
    'PyQt6',
    'PyQt6.QtCore',
    'PyQt6.QtGui',
    'PyQt6.QtWidgets',
    'PyQt6.sip',
    
    # 数据处理库
    'pandas',
    'openpyxl',
    'openpyxl.cell._writer',
    
    # 标准库
    'json',
    'os',
    'sys',
    'datetime',
    'configparser',
    'urllib.request',
    'logging',
    'typing',
    'winreg',
]

# -----------------------------------------------------------------------------
# 自定义模块导入
# -----------------------------------------------------------------------------
# 确保所有自定义模块都被包含
# config 模块
hiddenimports += [
    'config',
    'config.app_config',
    'config.constants',
]

# modules.schedule 模块
hiddenimports += [
    'modules',
    'modules.schedule',
    'modules.schedule.course_manager',
    'modules.schedule.theme_manager',
    'modules.schedule.schedule_window',
    'modules.schedule.course_tile',
]

# modules.duty 模块
hiddenimports += [
    'modules.duty',
    'modules.duty.group_calculator',
    'modules.duty.holiday_manager',
    'modules.duty.duty_window',
]

# ui 模块
hiddenimports += [
    'ui',
    'ui.settings_window',
    'ui.schedule_tab',
    'ui.duty_tab',
]

# tray 模块
hiddenimports += [
    'tray',
    'tray.tray_manager',
]

# -----------------------------------------------------------------------------
# 排除模块配置
# -----------------------------------------------------------------------------
# 排除不需要的模块以减小打包体积
excludes = [
    # 测试相关
    'unittest',
    'pytest',
    'test',
    
    # 开发工具
    'pdb',
    'doctest',
    
    # 不常用的标准库
    'email',
    'html',
    'http',
    'xmlrpc',
    'pydoc',
    
    # 数据科学库（如果不需要）
    'numpy',
    'scipy',
    'matplotlib',
    
    # 其他不需要的库
    'tkinter',
    'turtle',
]

# -----------------------------------------------------------------------------
# 分析配置
# -----------------------------------------------------------------------------
# 使用 Analysis 类分析依赖关系
a = Analysis(
    [script],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

# -----------------------------------------------------------------------------
# 可执行文件配置
# -----------------------------------------------------------------------------
# 生成可执行文件
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name=name,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=upx,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=console,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon,
)

# -----------------------------------------------------------------------------
# 打包说明
# -----------------------------------------------------------------------------
# 使用方法：
# 1. 确保已安装 PyInstaller: pip install pyinstaller
# 2. 运行打包命令: pyinstaller ClassManager.spec
# 3. 打包完成后，可执行文件位于 dist/ClassManager/ 目录下
# 4. 将整个 dist/ClassManager/ 目录分发给用户即可
#
# 注意事项：
# - 首次打包可能需要较长时间，因为需要分析依赖关系
# - 如果运行时出现模块缺失错误，请将缺失的模块添加到 hiddenimports 中
# - 如果打包体积过大，可以启用 upx 压缩或添加更多模块到 excludes 中
# - 确保所有数据文件和资源文件都已正确配置
