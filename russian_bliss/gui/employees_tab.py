from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QPushButton, QHBoxLayout, QDialog, QFormLayout, QLineEdit, QMessageBox
from PyQt6.QtCore import Qt
from models import Employee
from utils.validators import validate_phone
from utils.helpers import SortableItem

class EmployeesTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "ФИО", "Должность", "Телефон"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        self.table.horizontalHeader().setSortIndicatorShown(True)
        layout.addWidget(self.table)
        btn_layout = QHBoxLayout()
        for t in ("➕ Добавить", "✏️ Редактировать", "🗑 Удалить"):
            b = QPushButton(t); b.clicked.connect(lambda _, txt=t: self._on_click(txt)); btn_layout.addWidget(b)
        layout.addLayout(btn_layout)

    def refresh(self):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)
        for e in self.db.employees:
            r = self.table.rowCount()
            self.table.insertRow(r)
            item_id = SortableItem(str(e.id)); item_id.setData(Qt.ItemDataRole.UserRole, e.id); self.table.setItem(r, 0, item_id)
            self.table.setItem(r, 1, SortableItem(e.name))
            self.table.setItem(r, 2, SortableItem(e.position))
            self.table.setItem(r, 3, SortableItem(e.phone))
        self.table.setSortingEnabled(True)

    def _on_click(self, btn_text):
        r = self.table.currentRow()
        if btn_text == "➕ Добавить": self._open_dialog()
        elif btn_text == "✏️ Редактировать" and r >= 0:
            eid = int(self.table.item(r, 0).text())
            self._open_dialog(self.db.employees[[e.id for e in self.db.employees].index(eid)])
        elif btn_text == "🗑 Удалить" and r >= 0:
            eid = int(self.table.item(r, 0).text())
            if QMessageBox.question(self, "Подтверждение", "Удалить сотрудника?") == QMessageBox.StandardButton.Yes:
                try: self.db.delete_employee(eid); self.refresh()
                except ValueError as e: QMessageBox.warning(self, "Ошибка", str(e))

    def _open_dialog(self, emp: Employee = None):
        dlg = QDialog(self); form = QFormLayout(dlg); dlg.setWindowTitle("Сотрудник")
        name = QLineEdit(emp.name if emp else ""); pos = QLineEdit(emp.position if emp else ""); phone = QLineEdit(emp.phone if emp else "")
        form.addRow("ФИО:", name); form.addRow("Должность:", pos); form.addRow("Телефон:", phone)
        btn = QPushButton("Сохранить"); form.addRow(btn)
        def save():
            if not name.text().strip(): return QMessageBox.warning(dlg, "Ошибка", "ФИО обязательно")
            if not validate_phone(phone.text()): return QMessageBox.warning(dlg, "Ошибка", "Неверный формат телефона")
            obj = Employee(emp.id if emp else 0, name.text().strip(), pos.text().strip(), phone.text().strip())
            if emp: self.db.update_employee(obj)
            else: self.db.add_employee(obj)
            self.refresh(); dlg.close()
        btn.clicked.connect(save); dlg.exec()