#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 编程工具界面 - 基于 PyQt5
遵循 AI 编程工具界面设计最佳实践框架

核心设计原则：
1. 编辑器优先 - 代码编辑器占据界面主导位置（60%）
2. 三栏黄金比例布局 - 主编辑器 60%，左侧功能区 20%，右侧辅助区 20%
3. 简洁专业的视觉风格 - 深色模式优化，高对比度
4. AI 功能无缝整合 - 不干扰核心编码体验
"""

import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QTextEdit, QTreeWidget, QTreeWidgetItem, QTabWidget,
    QPushButton, QLabel, QLineEdit, QFrame, QScrollArea, QStatusBar,
    QMenuBar, QMenu, QAction, QToolBar, QDockWidget, QListWidget,
    QListWidgetItem, QSizePolicy, QSpacerItem, QGroupBox, QCheckBox
)
from PyQt5.QtCore import Qt, QTimer, QSize, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QPalette, QIcon, QTextCursor, QPixmap


class CodeEditor(QTextEdit):
    """
    代码编辑器组件
    - 使用等宽字体，14px 字号，22px 行高（1.57 倍行高）
    - 深色模式优化
    - 支持 AI 生成代码标识
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_editor()
        
    def setup_editor(self):
        # 设置等宽字体 - JetBrains Mono 或 Fira Code
        font = QFont("Courier New", 14)
        font.setStyleHint(QFont.Monospace)
        self.setFont(font)
        
        # 设置行高约为字号的 1.57 倍
        self.setLineWrapMode(QTextEdit.NoWrap)
        
        # 深色主题配色
        self.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: none;
                padding: 10px;
                selection-background-color: #264f78;
            }
            QTextEdit:focus {
                outline: none;
            }
        """)
        
        # 设置 placeholder
        self.setPlaceholderText("# 开始编写代码...\n# AI 助手已就绪")
        
    def insert_ai_code(self, code):
        """插入 AI 生成的代码，使用特殊标识"""
        cursor = self.textCursor()
        cursor.beginEditBlock()
        
        # 保存当前格式
        original_format = cursor.charFormat()
        
        # 创建 AI 代码格式（浅蓝色背景标识）
        ai_format = QTextCharFormat()
        ai_format.setBackground(QColor("#2d2d30"))
        ai_format.setForeground(QColor("#9cdcfe"))
        
        cursor.insertText(code + "\n", ai_format)
        cursor.endEditBlock()
        
    def get_current_code(self):
        """获取当前代码内容"""
        return self.toPlainText()


class FileExplorer(QTreeWidget):
    """
    文件资源管理器
    - 左侧功能区，占 20% 宽度
    - 显示项目结构
    """
    
    file_selected = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_explorer()
        
    def setup_explorer(self):
        # 深色主题
        self.setStyleSheet("""
            QTreeWidget {
                background-color: #252526;
                color: #cccccc;
                border: none;
                border-right: 1px solid #3c3c3c;
            }
            QTreeWidget::item {
                height: 28px;
                padding: 4px;
            }
            QTreeWidget::item:hover {
                background-color: #2a2d2e;
            }
            QTreeWidget::item:selected {
                background-color: #37373d;
            }
            QHeaderView::section {
                background-color: #252526;
                color: #cccccc;
                border: none;
                padding: 4px;
            }
        """)
        
        # 设置列
        self.setHeaderHidden(True)
        self.setColumnCount(1)
        
        # 示例项目结构
        self.populate_tree()
        
    def populate_tree(self):
        """填充示例项目结构"""
        # 项目根节点
        root_items = {
            "📁 project_root": [
                ("📁 src", [
                    ("📄 main.py",),
                    ("📄 utils.py",),
                    ("📄 config.py",),
                ]),
                ("📁 tests", [
                    ("📄 test_main.py",),
                    ("📄 test_utils.py",),
                ]),
                ("📁 docs", [
                    ("📄 README.md",),
                    ("📄 API.md",),
                ]),
                ("📄 requirements.txt",),
                ("📄 .gitignore",),
            ]
        }
        
        for root_name, children in root_items.items():
            root_item = QTreeWidgetItem([root_name])
            root_item.setForeground(0, QColor("#569cd6"))
            
            for child in children:
                if isinstance(child, tuple):
                    child_item = QTreeWidgetItem([child[0]])
                    if child[0].endswith(".py"):
                        child_item.setForeground(0, QColor("#4ec9b0"))
                    elif child[0].endswith(".md"):
                        child_item.setForeground(0, QColor("#ce9178"))
                    else:
                        child_item.setForeground(0, QColor("#cccccc"))
                    root_item.addChild(child_item)
                    
                    # 如果有子项
                    if len(child) > 1 and isinstance(child[1], (list, tuple)):
                        for sub_child in child[1]:
                            sub_item = QTreeWidgetItem([sub_child[0]])
                            sub_item.setForeground(0, QColor("#cccccc"))
                            child_item.addChild(sub_item)
                else:
                    child_item = QTreeWidgetItem([child])
                    root_item.addChild(child_item)
            
            self.addTopLevelItem(root_item)
        
        self.expandAll()


class AIPanel(QWidget):
    """
    AI 助手面板
    - 右侧辅助区，占 20% 宽度
    - 支持自然语言交互
    - AI 生成代码建议
    """
    
    code_generated = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_panel()
        
    def setup_panel(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 标题栏
        title_frame = QFrame()
        title_frame.setFixedHeight(50)
        title_frame.setStyleSheet("""
            QFrame {
                background-color: #2d2d30;
                border-bottom: 1px solid #3c3c3c;
            }
            QLabel {
                color: #ffffff;
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
            }
        """)
        title_layout = QHBoxLayout(title_frame)
        title_label = QLabel("🤖 AI 助手")
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        # AI 开关按钮
        self.ai_toggle = QCheckBox("启用 AI")
        self.ai_toggle.setChecked(True)
        self.ai_toggle.setStyleSheet("""
            QCheckBox {
                color: #cccccc;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
            }
        """)
        title_layout.addWidget(self.ai_toggle)
        
        layout.addWidget(title_frame)
        
        # 对话历史区域
        self.chat_history = QScrollArea()
        self.chat_history.setWidgetResizable(True)
        self.chat_history.setStyleSheet("""
            QScrollArea {
                background-color: #1e1e1e;
                border: none;
            }
        """)
        
        self.chat_content = QWidget()
        self.chat_layout = QVBoxLayout(self.chat_content)
        self.chat_layout.setAlignment(Qt.AlignTop)
        self.chat_layout.setSpacing(12)
        self.chat_layout.setContentsMargins(12, 12, 12, 12)
        
        self.chat_history.setWidget(self.chat_content)
        layout.addWidget(self.chat_history, stretch=1)
        
        # 输入区域
        input_frame = QFrame()
        input_frame.setFixedHeight(120)
        input_frame.setStyleSheet("""
            QFrame {
                background-color: #2d2d30;
                border-top: 1px solid #3c3c3c;
            }
        """)
        input_layout = QVBoxLayout(input_frame)
        input_layout.setContentsMargins(12, 12, 12, 12)
        input_layout.setSpacing(8)
        
        # 输入框
        self.input_field = QTextEdit()
        self.input_field.setPlaceholderText("描述你想要的功能...")
        self.input_field.setMaximumHeight(60)
        self.input_field.setStyleSheet("""
            QTextEdit {
                background-color: #3c3c3c;
                color: #ffffff;
                border: 1px solid #5a5a5a;
                border-radius: 6px;
                padding: 8px;
                font-size: 14px;
            }
            QTextEdit:focus {
                border: 1px solid #007acc;
            }
        """)
        input_layout.addWidget(self.input_field)
        
        # 发送按钮
        send_btn = QPushButton("✨ 生成代码")
        send_btn.setFixedHeight(36)
        send_btn.setCursor(Qt.PointingHandCursor)
        send_btn.setStyleSheet("""
            QPushButton {
                background-color: #007acc;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0066a8;
            }
            QPushButton:pressed {
                background-color: #005595;
            }
        """)
        send_btn.clicked.connect(self.send_request)
        input_layout.addWidget(send_btn)
        
        layout.addWidget(input_frame)
        
        # 添加欢迎消息
        self.add_chat_message("ai", "你好！我是你的 AI 编程助手。告诉我你想要实现什么功能，我会帮你生成代码。")
        
    def add_chat_message(self, sender, message):
        """添加聊天消息"""
        msg_frame = QFrame()
        msg_frame.setStyleSheet("""
            QFrame {
                background-color: %s;
                border-radius: 8px;
                padding: 10px;
            }
        """ % ("#2d2d30" if sender == "ai" else "#0e639c"))
        
        msg_layout = QVBoxLayout(msg_frame)
        msg_layout.setContentsMargins(12, 10, 12, 10)
        
        label = QLabel(message)
        label.setWordWrap(True)
        label.setStyleSheet("color: #cccccc; font-size: 14px;")
        msg_layout.addWidget(label)
        
        self.chat_layout.addWidget(msg_frame)
        
        # 自动滚动到底部
        QTimer.singleShot(100, lambda: self.chat_history.verticalScrollBar().setValue(
            self.chat_history.verticalScrollBar().maximum()
        ))
        
    def send_request(self):
        """发送 AI 请求"""
        text = self.input_field.toPlainText().strip()
        if not text:
            return
            
        # 添加用户消息
        self.add_chat_message("user", text)
        self.input_field.clear()
        
        # 模拟 AI 响应（实际应用中应调用 AI API）
        QTimer.singleShot(1000, lambda: self.simulate_ai_response(text))
        
    def simulate_ai_response(self, request):
        """模拟 AI 响应"""
        # 示例响应
        response_text = f"我理解了你的需求：'{request}'\n\n以下是生成的代码示例："
        self.add_chat_message("ai", response_text)
        
        # 生成示例代码
        sample_code = '''def example_function():
    """这是一个示例函数"""
    result = []
    for i in range(10):
        if i % 2 == 0:
            result.append(i * 2)
    return result'''
        
        # 发送代码到编辑器
        self.code_generated.emit(sample_code)
        
        # 添加代码块到聊天
        code_frame = QFrame()
        code_frame.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border: 1px solid #3c3c3c;
                border-radius: 6px;
                margin: 5px;
            }
        """)
        code_layout = QVBoxLayout(code_frame)
        code_layout.setContentsMargins(10, 10, 10, 10)
        
        code_label = QLabel("<pre style='color: #9cdcfe; font-family: Courier New; font-size: 13px;'>" + 
                          sample_code + "</pre>")
        code_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        code_layout.addWidget(code_label)
        
        self.chat_layout.addWidget(code_frame)


class TerminalPanel(QWidget):
    """
    终端面板
    - 底部面板
    - 显示输出和调试信息
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_terminal()
        
    def setup_terminal(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 标签页
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background-color: #1e1e1e;
            }
            QTabBar::tab {
                background-color: #2d2d30;
                color: #cccccc;
                padding: 8px 16px;
                border: none;
                border-right: 1px solid #3c3c3c;
            }
            QTabBar::tab:selected {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QTabBar::tab:hover:!selected {
                background-color: #3c3c3c;
            }
        """)
        
        # 终端标签
        terminal_widget = QTextEdit()
        terminal_widget.setReadOnly(True)
        terminal_widget.setFont(QFont("Courier New", 12))
        terminal_widget.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #cccccc;
                border: none;
                padding: 10px;
            }
        """)
        terminal_widget.setText("""[INFO] 项目已加载
[INFO] Python 3.12.10
[READY] 等待命令...
""")
        tabs.addTab(terminal_widget, "📟 终端")
        
        # 问题标签
        problems_widget = QListWidget()
        problems_widget.setStyleSheet("""
            QListWidget {
                background-color: #1e1e1e;
                color: #cccccc;
                border: none;
            }
            QListWidget::item {
                padding: 6px;
                border-bottom: 1px solid #2d2d30;
            }
            QListWidget::item:hover {
                background-color: #2a2d2e;
            }
        """)
        
        # 示例问题
        problems = [
            ("⚠️ 警告：未使用的导入 'os'", "#FFC107"),
            ("✓ 所有测试通过", "#28A745"),
            ("ℹ️ 提示：考虑使用类型注解", "#007acc"),
        ]
        
        for problem_text, color in problems:
            item = QListWidgetItem(problem_text)
            item.setForeground(QColor(color))
            problems_widget.addItem(item)
        
        tabs.addTab(problems_widget, "⚠️ 问题")
        
        # 输出标签
        output_widget = QTextEdit()
        output_widget.setReadOnly(True)
        output_widget.setFont(QFont("Courier New", 12))
        output_widget.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #cccccc;
                border: none;
                padding: 10px;
            }
        """)
        tabs.addTab(output_widget, "📤 输出")
        
        layout.addWidget(tabs)


class StatusBarCustom(QStatusBar):
    """
    自定义状态栏
    - 显示项目状态、AI 状态等信息
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_statusbar()
        
    def setup_statusbar(self):
        self.setStyleSheet("""
            QStatusBar {
                background-color: #007acc;
                color: white;
                border-top: 1px solid #005a9e;
            }
            QLabel {
                color: white;
                padding: 2px 8px;
            }
        """)
        
        # 左侧状态
        self.left_label = QLabel("✓ 就绪")
        self.addWidget(self.left_label)
        
        # 中间状态 - AI 状态
        self.ai_label = QLabel("🤖 AI 在线")
        self.addWidget(self.ai_label, 1)
        
        # 右侧状态
        self.right_label = QLabel("UTF-8 | Python 3.12 | Ln 1, Col 1")
        self.addPermanentWidget(self.right_label)


class MainWindow(QMainWindow):
    """
    主窗口
    - 实现三栏黄金比例布局
    - 主编辑器 60%，左侧 20%，右侧 20%
    """
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI 编程助手 - 高效开发环境")
        self.setMinimumSize(1400, 900)
        self.resize(1600, 1000)
        
        self.setup_ui()
        self.setup_menu()
        self.setup_toolbar()
        
    def setup_ui(self):
        """设置主界面"""
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 创建水平分割器（三栏布局）
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(1)
        splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #3c3c3c;
            }
            QSplitter::handle:hover {
                background-color: #007acc;
            }
        """)
        
        # 左侧面板 - 文件资源管理器（20%）
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(0)
        
        # 侧边栏标题
        sidebar_title = QLabel("📁 资源管理器")
        sidebar_title.setFixedHeight(40)
        sidebar_title.setStyleSheet("""
            QLabel {
                background-color: #252526;
                color: #bbbbbb;
                padding-left: 12px;
                font-size: 13px;
                font-weight: bold;
                border-bottom: 1px solid #3c3c3c;
            }
        """)
        left_layout.addWidget(sidebar_title)
        
        # 文件树
        self.file_explorer = FileExplorer()
        left_layout.addWidget(self.file_explorer)
        
        splitter.addWidget(left_panel)
        
        # 中央面板 - 代码编辑器（60%）
        center_panel = QWidget()
        center_layout = QVBoxLayout(center_panel)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)
        
        # 编辑器标签页
        self.editor_tabs = QTabWidget()
        self.editor_tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
            }
            QTabBar::tab {
                background-color: #2d2d30;
                color: #969696;
                padding: 10px 20px;
                border: none;
                border-right: 1px solid #1e1e1e;
                min-width: 120px;
            }
            QTabBar::tab:selected {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QTabBar::tab:hover:!selected {
                background-color: #3c3c3c;
            }
            QTabBar::close-button {
                image: none;
                subcontrol-position: right;
            }
        """)
        
        # 代码编辑器
        self.code_editor = CodeEditor()
        self.editor_tabs.addTab(self.code_editor, "📄 main.py")
        
        center_layout.addWidget(self.editor_tabs)
        
        # 底部终端面板
        self.terminal_panel = TerminalPanel()
        bottom_splitter = QSplitter(Qt.Vertical)
        bottom_splitter.addWidget(center_panel)
        bottom_splitter.addWidget(self.terminal_panel)
        bottom_splitter.setStretchFactor(0, 3)
        bottom_splitter.setStretchFactor(1, 1)
        
        splitter.addWidget(bottom_splitter)
        
        # 右侧面板 - AI 助手（20%）
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)
        
        self.ai_panel = AIPanel()
        self.ai_panel.code_generated.connect(self.insert_ai_code)
        right_layout.addWidget(self.ai_panel)
        
        splitter.addWidget(right_panel)
        
        # 设置分割比例（20% : 60% : 20%）
        splitter.setSizes([320, 960, 320])
        
        main_layout.addWidget(splitter)
        
        # 状态栏
        self.status_bar = StatusBarCustom()
        self.setStatusBar(self.status_bar)
        
    def setup_menu(self):
        """设置菜单栏"""
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar {
                background-color: #3c3c3c;
                color: #cccccc;
                border-bottom: 1px solid #2d2d30;
            }
            QMenuBar::item {
                padding: 8px 12px;
            }
            QMenuBar::item:selected {
                background-color: #505050;
            }
            QMenu {
                background-color: #2d2d30;
                color: #cccccc;
                border: 1px solid #3c3c3c;
            }
            QMenu::item {
                padding: 8px 30px;
            }
            QMenu::item:selected {
                background-color: #007acc;
            }
            QMenu::separator {
                height: 1px;
                background: #3c3c3c;
                margin: 4px 10px;
            }
        """)
        
        # 文件菜单
        file_menu = menubar.addMenu("文件 (&F)")
        new_action = QAction("新建 (&N)", self)
        new_action.setShortcut("Ctrl+N")
        file_menu.addAction(new_action)
        
        open_action = QAction("打开 (&O)", self)
        open_action.setShortcut("Ctrl+O")
        file_menu.addAction(open_action)
        
        save_action = QAction("保存 (&S)", self)
        save_action.setShortcut("Ctrl+S")
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出 (&X)", self)
        exit_action.setShortcut("Ctrl+Q")
        file_menu.addAction(exit_action)
        
        # 编辑菜单
        edit_menu = menubar.addMenu("编辑 (&E)")
        undo_action = QAction("撤销 (&U)", self)
        undo_action.setShortcut("Ctrl+Z")
        edit_menu.addAction(undo_action)
        
        redo_action = QAction("重做 (&R)", self)
        redo_action.setShortcut("Ctrl+Y")
        edit_menu.addAction(redo_action)
        
        edit_menu.addSeparator()
        
        find_action = QAction("查找 (&F)", self)
        find_action.setShortcut("Ctrl+F")
        edit_menu.addAction(find_action)
        
        replace_action = QAction("替换 (&H)", self)
        replace_action.setShortcut("Ctrl+H")
        edit_menu.addAction(replace_action)
        
        # AI 菜单
        ai_menu = menubar.addMenu("AI (&A)")
        generate_action = QAction("生成代码 (&G)", self)
        generate_action.setShortcut("Ctrl+Space")
        ai_menu.addAction(generate_action)
        
        explain_action = QAction("解释代码 (&E)", self)
        explain_action.setShortcut("Ctrl+Shift+E")
        ai_menu.addAction(explain_action)
        
        refactor_action = QAction("重构代码 (&R)", self)
        refactor_action.setShortcut("Ctrl+Shift+R")
        ai_menu.addAction(refactor_action)
        
        ai_menu.addSeparator()
        
        toggle_ai = QAction("切换 AI 面板 (&T)", self)
        toggle_ai.setShortcut("Ctrl+Shift+A")
        ai_menu.addAction(toggle_ai)
        
        # 视图菜单
        view_menu = menubar.addMenu("视图 (&V)")
        toggle_terminal = QAction("切换终端 (&T)", self)
        toggle_terminal.setShortcut("Ctrl+`")
        view_menu.addAction(toggle_terminal)
        
        toggle_sidebar = QAction("切换侧边栏 (&S)", self)
        toggle_sidebar.setShortcut("Ctrl+B")
        view_menu.addAction(toggle_sidebar)
        
        # 帮助菜单
        help_menu = menubar.addMenu("帮助 (&H)")
        about_action = QAction("关于 (&A)", self)
        help_menu.addAction(about_action)
        
    def setup_toolbar(self):
        """设置工具栏"""
        toolbar = QToolBar("主工具栏")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(20, 20))
        toolbar.setStyleSheet("""
            QToolBar {
                background-color: #3c3c3c;
                border-bottom: 1px solid #2d2d30;
                padding: 4px;
                spacing: 4px;
            }
            QToolButton {
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 4px;
                padding: 6px 10px;
                color: #cccccc;
            }
            QToolButton:hover {
                background-color: #505050;
                border: 1px solid #505050;
            }
            QToolButton:pressed {
                background-color: #007acc;
            }
            QToolButton:checked {
                background-color: #007acc;
            }
            QToolBar::separator {
                width: 1px;
                background: #505050;
                margin: 4px 8px;
            }
        """)
        
        self.addToolBar(Qt.TopToolBarArea, toolbar)
        
        # 添加工具按钮
        toolbar.addAction("📄 新建")
        toolbar.addAction("📂 打开")
        toolbar.addAction("💾 保存")
        toolbar.addSeparator()
        toolbar.addAction("↩️ 撤销")
        toolbar.addAction("↪️ 重做")
        toolbar.addSeparator()
        toolbar.addAction("🔍 查找")
        toolbar.addSeparator()
        toolbar.addAction("🤖 AI 生成")
        toolbar.addAction("💡 解释")
        toolbar.addSeparator()
        toolbar.addAction("▶️ 运行")
        toolbar.addAction("🐛 调试")
        
    def insert_ai_code(self, code):
        """插入 AI 生成的代码"""
        self.code_editor.insert_ai_code(code)
        self.status_bar.left_label.setText("✓ AI 代码已插入")
        
        # 3 秒后恢复状态
        QTimer.singleShot(3000, lambda: self.status_bar.left_label.setText("✓ 就绪"))


def main():
    """主函数"""
    # 启用高分屏支持
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    
    app = QApplication(sys.argv)
    
    # 设置应用程序样式
    app.setStyle("Fusion")
    
    # 创建主窗口
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
