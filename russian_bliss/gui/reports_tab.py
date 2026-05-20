from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QDateEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QComboBox, QLabel, QMessageBox,
    QDialog, QFormLayout
)
from PyQt6.QtCore import QDate
from printing.route_sheet import generate_html
from printing.printer import RouteSheetPrinter

class ReportsTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        ctrl = QHBoxLayout()
        self.start = QDateEdit()
        self.start.setDate(QDate.currentDate().addDays(-7))
        self.start.setCalendarPopup(True)
        
        self.end = QDateEdit()
        self.end.setDate(QDate.currentDate())
        self.end.setCalendarPopup(True)
        
        self.btn_rev = QPushButton("💰 Выручка")
        self.btn_load = QPushButton("📈 Загрузка")
        self.btn_route = QPushButton("🗺 Маршрутный лист")
        
        ctrl.addWidget(QLabel("Период:"))
        ctrl.addWidget(self.start)
        ctrl.addWidget(self.end)
        ctrl.addWidget(self.btn_rev)
        ctrl.addWidget(self.btn_load)
        ctrl.addWidget(self.btn_route)
        layout.addLayout(ctrl)

        self.table = QTableWidget()
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)

        self.btn_rev.clicked.connect(self._revenue)
        self.btn_load.clicked.connect(self._load)
        self.btn_route.clicked.connect(self._route)

    def _revenue(self):
        s = self.start.date().toString("yyyy-MM-dd")
        e = self.end.date().toString("yyyy-MM-dd")
        total = sum(o.total for o in self.db.orders + self.db.history if s <= o.date <= e and o.status == "completed")
        
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Период", "Выручка"])
        self.table.setRowCount(1)
        self.table.setItem(0, 0, QTableWidgetItem(f"{s} — {e}"))
        self.table.setItem(0, 1, QTableWidgetItem(f"{total:,.2f} ₽"))

    def _load(self):
        load = {}
        for o in self.db.orders + self.db.history:
            load[o.employee_id] = load.get(o.employee_id, 0) + 1
            
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ID", "Мастер", "Заказов"])
        self.table.setRowCount(len(load))
        
        emp_map = {e.id: e.name for e in self.db.employees}
        for i, (eid, cnt) in enumerate(sorted(load.items(), key=lambda x: x[1], reverse=True)):
            self.table.setItem(i, 0, QTableWidgetItem(str(eid)))
            self.table.setItem(i, 1, QTableWidgetItem(emp_map.get(eid, "Удалён")))
            self.table.setItem(i, 2, QTableWidgetItem(str(cnt)))

    def _route(self):
        if not self.db.employees:
            return QMessageBox.warning(self, "Ошибка", "Нет сотрудников")
            
        dlg = QDialog(self)
        dlg.setWindowTitle("Выбор мастера и даты")
        form = QFormLayout(dlg)
        
        cb = QComboBox()
        [cb.addItem(f"{e.id} | {e.name}", e.id) for e in self.db.employees]
        
        d = QDateEdit()
        d.setDate(QDate(2026, 5, 12)) 
        d.setCalendarPopup(True)
        
        form.addRow("Сотрудник:", cb)
        form.addRow("Дата:", d)
        
        btn = QPushButton("Сформировать")
        form.addRow(btn)
        
        def go():
            emp_id = cb.currentData()
            date_str = d.date().toString("yyyy-MM-dd")
            
            orders = self.db.get_orders_for_route(emp_id, date_str)
            
            if not orders:
                QMessageBox.information(dlg, "Пусто", 
                    f"На {date_str} у выбранного мастера нет активных заказов.\n"
                    f"Тестовая база содержит даты только с 10.05.2026 по 20.05.2026.")
                return

            emp = self.db.employees[[e.id for e in self.db.employees].index(emp_id)]
            html = generate_html(emp.name, date_str, orders, self.db.clients, self.db.services)
            
            RouteSheetPrinter(html, self).exec()
            dlg.close()
            
        btn.clicked.connect(go)
        dlg.exec()