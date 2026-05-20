from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QTableWidget, QPushButton, QHBoxLayout, QDialog, QFormLayout, 
                             QComboBox, QDateEdit, QTimeEdit, QTextEdit, QListWidget, QListWidgetItem, QMessageBox, QAbstractItemView)
from PyQt6.QtCore import Qt, QDate, QTime
from models import Order
from utils.helpers import SortableItem, parse_date, parse_time

class OrdersTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "Дата", "Время", "Клиент", "Мастер", "Статус", "Сумма"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        self.table.horizontalHeader().setSortIndicatorShown(True)
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        for t in ("➕ Новый заказ", "🔄 Изменить статус", "🗑 Удалить"):
            b = QPushButton(t); b.clicked.connect(lambda _, txt=t: self._on_click(txt)); btn_layout.addWidget(b)
        layout.addLayout(btn_layout)

    def refresh(self):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)
        cl_map = {c.id: c.name for c in self.db.clients}
        emp_map = {e.id: e.name for e in self.db.employees}
        for o in self.db.orders:
            r = self.table.rowCount()
            self.table.insertRow(r)
            item_id = SortableItem(str(o.id)); item_id.setData(Qt.ItemDataRole.UserRole, o.id); self.table.setItem(r, 0, item_id)
            item_date = SortableItem(o.date); item_date.setData(Qt.ItemDataRole.UserRole, parse_date(o.date)); self.table.setItem(r, 1, item_date)
            item_time = SortableItem(o.time); item_time.setData(Qt.ItemDataRole.UserRole, parse_time(o.time)); self.table.setItem(r, 2, item_time)
            self.table.setItem(r, 3, SortableItem(cl_map.get(o.client_id, "?")))
            self.table.setItem(r, 4, SortableItem(emp_map.get(o.employee_id, "?")))
            self.table.setItem(r, 5, SortableItem(o.status))
            item_total = SortableItem(f"{o.total:.2f}"); item_total.setData(Qt.ItemDataRole.UserRole, o.total); self.table.setItem(r, 6, item_total)
        self.table.setSortingEnabled(True)

    def _on_click(self, btn_text):
        r = self.table.currentRow()
        if btn_text == "➕ Новый заказ": self._create()
        elif btn_text == "🔄 Изменить статус" and r >= 0: self._change_status()
        elif btn_text == "🗑 Удалить" and r >= 0:
            oid = int(self.table.item(r, 0).text())
            if QMessageBox.question(self, "Подтверждение", "Удалить заказ?") == QMessageBox.StandardButton.Yes:
                self.db.orders = [o for o in self.db.orders if o.id != oid]
                self.db._save(); self.refresh()

    def _create(self):
        dlg = QDialog(self); dlg.setWindowTitle("Новый заказ"); form = QFormLayout(dlg)
        cb_cli = QComboBox(); [cb_cli.addItem(f"{c.id} | {c.name}", c.id) for c in self.db.clients]
        cb_emp = QComboBox(); [cb_emp.addItem(f"{e.id} | {e.name}", e.id) for e in self.db.employees]
        date = QDateEdit(); date.setDate(QDate.currentDate()); date.setCalendarPopup(True)
        time = QTimeEdit(); time.setTime(QTime.currentTime())
        addr = QTextEdit(); addr.setMaximumHeight(50); addr.setPlaceholderText("Адрес выполнения")
        note = QTextEdit(); note.setMaximumHeight(50); note.setPlaceholderText("Примечание")
        lst = QListWidget(); lst.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        for s in self.db.services:
            item = QListWidgetItem(f"{s.name} | {s.price} ₽"); item.setData(Qt.ItemDataRole.UserRole, s.id); lst.addItem(item)
        for w in (cb_cli, cb_emp, date, time, addr, note, lst): 
            form.addRow({cb_cli:"Клиент:", cb_emp:"Мастер:", date:"Дата:", time:"Время:", addr:"Адрес:", note:"Примечание:", lst:"Услуги:"}.get(w, ""), w)
        btn = QPushButton("Создать"); form.addRow(btn)
        def save():
            if not self.db.clients or not self.db.employees: return QMessageBox.warning(self, "Ошибка", "Заполните справочники")
            s_ids = [lst.item(i).data(Qt.ItemDataRole.UserRole) for i in range(lst.count()) if lst.item(i).isSelected()]
            if not s_ids: return QMessageBox.warning(self, "Ошибка", "Выберите хотя бы одну услугу")
            o = Order(0, cb_cli.currentData(), cb_emp.currentData(), s_ids, date.date().toString("yyyy-MM-dd"), time.time().toString("HH:mm"), addr.toPlainText(), note.toPlainText())
            self.db.add_order(o); self.refresh(); dlg.close()
        btn.clicked.connect(save); dlg.exec()

    def _change_status(self):
        r = self.table.currentRow()
        if r < 0: return QMessageBox.warning(self, "Ошибка", "Выберите заказ")
        oid = int(self.table.item(r, 0).text())
        dlg = QDialog(self); form = QFormLayout(dlg); dlg.setWindowTitle("Статус")
        cb = QComboBox(); cb.addItems(["new", "in_progress", "completed", "cancelled"]); cb.setCurrentText(self.db.orders[[o.id for o in self.db.orders].index(oid)].status)
        form.addRow("Статус:", cb); btn = QPushButton("Сохранить"); form.addRow(btn)
        def save(): self.db.change_status(oid, cb.currentText()); self.refresh(); dlg.close()
        btn.clicked.connect(save); dlg.exec()