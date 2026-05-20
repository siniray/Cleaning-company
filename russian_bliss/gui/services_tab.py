from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QPushButton, QHBoxLayout, QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QSpinBox, QMessageBox
from PyQt6.QtCore import Qt
from models import Service
from utils.helpers import SortableItem

class ServicesTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Название", "Цена (₽)", "Длит. (мин)"])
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
        for s in self.db.services:
            r = self.table.rowCount()
            self.table.insertRow(r)
            item_id = SortableItem(str(s.id)); item_id.setData(Qt.ItemDataRole.UserRole, s.id); self.table.setItem(r, 0, item_id)
            self.table.setItem(r, 1, SortableItem(s.name))
            item_price = SortableItem(f"{s.price:.2f}"); item_price.setData(Qt.ItemDataRole.UserRole, s.price); self.table.setItem(r, 2, item_price)
            item_dur = SortableItem(str(s.duration_min)); item_dur.setData(Qt.ItemDataRole.UserRole, s.duration_min); self.table.setItem(r, 3, item_dur)
        self.table.setSortingEnabled(True)

    def _on_click(self, btn_text):
        r = self.table.currentRow()
        if btn_text == "➕ Добавить": self._open_dialog()
        elif btn_text == "✏️ Редактировать" and r >= 0:
            sid = int(self.table.item(r, 0).text())
            self._open_dialog(self.db.services[[s.id for s in self.db.services].index(sid)])
        elif btn_text == "🗑 Удалить" and r >= 0:
            sid = int(self.table.item(r, 0).text())
            if QMessageBox.question(self, "Подтверждение", "Удалить услугу?") == QMessageBox.StandardButton.Yes:
                try: self.db.delete_service(sid); self.refresh()
                except ValueError as e: QMessageBox.warning(self, "Ошибка", str(e))

    def _open_dialog(self, s: Service = None):
        dlg = QDialog(self); form = QFormLayout(dlg); dlg.setWindowTitle("Услуга")
        name = QLineEdit(s.name if s else "")
        price = QDoubleSpinBox(); price.setMaximum(999999); price.setPrefix("₽ "); price.setDecimals(2); price.setValue(s.price if s else 0)
        dur = QSpinBox(); dur.setRange(1, 9999); dur.setValue(s.duration_min if s else 60)
        form.addRow("Название:", name); form.addRow("Цена:", price); form.addRow("Длительность (мин):", dur)
        btn = QPushButton("Сохранить"); form.addRow(btn)
        def save():
            if not name.text().strip(): return QMessageBox.warning(dlg, "Ошибка", "Название обязательно")
            obj = Service(s.id if s else 0, name.text().strip(), price.value(), dur.value())
            if s: self.db.update_service(obj)
            else: self.db.add_service(obj)
            self.refresh(); dlg.close()
        btn.clicked.connect(save); dlg.exec()