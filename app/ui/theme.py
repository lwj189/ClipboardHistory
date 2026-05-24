LIGHT_BLUE_STYLESHEET = """
QWidget {
    background-color: #E6F2FF;
    color: #2C3E50;
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    font-size: 13px;
}

QMainWindow {
    background-color: #E6F2FF;
}

QLineEdit {
    background-color: #FFFFFF;
    border: 2px solid #8CB8E8;
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 14px;
    color: #2C3E50;
}
QLineEdit:focus {
    border-color: #4A90D9;
}

QPushButton {
    background-color: #B3D9FF;
    border: 1px solid #8CB8E8;
    border-radius: 6px;
    padding: 6px 12px;
    color: #2C3E50;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #99CCFF;
    border-color: #4A90D9;
}
QPushButton:pressed {
    background-color: #4A90D9;
    color: #FFFFFF;
}

QScrollArea {
    border: none;
    background-color: transparent;
}
QScrollBar:vertical {
    background-color: #D6E9FF;
    width: 10px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background-color: #8CB8E8;
    border-radius: 5px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background-color: #4A90D9;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QDialog {
    background-color: #E6F2FF;
}
QSpinBox, QComboBox {
    background-color: #FFFFFF;
    border: 1px solid #8CB8E8;
    border-radius: 4px;
    padding: 4px 8px;
}
QComboBox::drop-down {
    border: none;
}
QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    border: 1px solid #8CB8E8;
    selection-background-color: #B3D9FF;
}

QLabel#status_label {
    color: #5A7A9A;
    font-size: 12px;
    padding: 4px 8px;
}

HistoryItemWidget {
    background-color: #FFFFFF;
    border: 1px solid #CCE0FF;
    border-radius: 8px;
    margin: 3px 6px;
    padding: 6px;
}
HistoryItemWidget:hover {
    background-color: #F0F7FF;
    border-color: #4A90D9;
}

HistoryItemWidget[pinned="true"] {
    background-color: #FFF8E1;
    border-left: 3px solid #4A90D9;
}

QPushButton#pin_btn, QPushButton#delete_btn {
    background-color: transparent;
    border: none;
    font-size: 16px;
    padding: 4px 8px;
}
QPushButton#pin_btn:hover, QPushButton#delete_btn:hover {
    background-color: #D6E9FF;
    border-radius: 4px;
}
QPushButton#delete_btn:hover {
    background-color: #FFD6D6;
}

QPushButton#settings_btn {
    background-color: #B3D9FF;
    border: 1px solid #8CB8E8;
    border-radius: 6px;
    padding: 8px 14px;
    font-size: 14px;
}
QPushButton#settings_btn:hover {
    background-color: #99CCFF;
}
"""
