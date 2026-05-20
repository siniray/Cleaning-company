from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QPushButton, QHBoxLayout, QDialog, QFormLayout, QLineEdit, QMessageBox
from PyQt6.QtCore import Qt
from models import Client
from utils.validators import validate_phone
from utils.helpers import SortableItem

class ClientsTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "ФИО", "Телефон", "Адрес"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        self.table.horizontalHeader().setSortIndicatorShown(True)
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("➕ Добавить")
        self.btn_edit = QPushButton("✏️ Редактировать")
        self.btn_del = QPushButton("🗑 Удалить")
        for b in (self.btn_add, self.btn_edit, self.btn_del):
            btn_layout.addWidget(b)
            b.clicked.connect(lambda _, btn=b.text(): self._on_click(btn))
        layout.addLayout(btn_layout)

    def refresh(self):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)
        for c in self.db.clients:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            item_id = SortableItem(str(c.id))
            item_id.setData(Qt.ItemDataRole.UserRole, c.id)
            self.table.setItem(row, 0, item_id)
            
            self.table.setItem(row, 1, SortableItem(c.name))
            self.table.setItem(row, 2, SortableItem(c.phone))
            self.table.setItem(row, 3, SortableItem(c.address))
        self.table.setSortingEnabled(True)

    def _on_click(self, btn_text):
        row = self.table.currentRow()
        if btn_text == "➕ Добавить":
            self._open_dialog()
        elif btn_text == "✏️ Редактировать" and row >= 0:
            cid = int(self.table.item(row, 0).text())
            self._open_dialog(self.db.clients[[c.id for c in self.db.clients].index(cid)])
        elif btn_text == "🗑 Удалить" and row >= 0:
            cid = int(self.table.item(row, 0).text())
            if QMessageBox.question(self, "Подтверждение", "Удалить клиента?") == QMessageBox.StandardButton.Yes:
                try:
                    self.db.delete_client(cid)
                    self.refresh()
                except ValueError as e:
                    QMessageBox.warning(self, "Ошибка", str(e))

    def _open_dialog(self, client: Client = None):
        dlg = QDialog(self)
        dlg.setWindowTitle("Клиент")
        form = QFormLayout(dlg)
        name_le = QLineEdit(client.name if client else "")
        phone_le = QLineEdit(client.phone if client else "")
        addr_le = QLineEdit(client.address if client else "")
        form.addRow("ФИО:", name_le)
        form.addRow("Телефон:", phone_le)
        form.addRow("Адрес:", addr_le)
        btn = QPushButton("Сохранить")
        form.addRow(btn)
        def save():
            if not name_le.text().strip(): return QMessageBox.warning(self, "Ошибка", "ФИО обязательно")
            if not validate_phone(phone_le.text()): return QMessageBox.warning(self, "Ошибка", "Неверный формат телефона")
            c = Client(client.id if client else 0, name_le.text().strip(), phone_le.text().strip(), addr_le.text().strip())
            if client: self.db.update_client(c)
            else: self.db.add_client(c)
            self.refresh()
            dlg.close()
        btn.clicked.connect(save)
        dlg.exec()