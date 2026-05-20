from PyQt6.QtWidgets import QMainWindow, QTabWidget, QVBoxLayout, QWidget, QPushButton, QHBoxLayout, QMessageBox, QLabel
from PyQt6.QtCore import Qt
from gui.clients_tab import ClientsTab
from gui.services_tab import ServicesTab
from gui.employees_tab import EmployeesTab
from gui.orders_tab import OrdersTab
from gui.history_tab import HistoryTab
from gui.reports_tab import ReportsTab

class MainWindow(QMainWindow):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.tabs = {}
        self._setup_ui()

    def _setup_ui(self):
        self.setWindowTitle("🧼 Русский Блеск — Управление")
        self.resize(1200, 750)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # Верхняя панель
        header = QHBoxLayout()
        logo = QLabel("🧼 <b>Русский Блеск</b>")
        logo.setStyleSheet("font-size: 14pt; padding: 5px;")
        header.addWidget(logo)
        header.addStretch()

        self.btn_refresh = QPushButton("🔄 Обновить данные")
        self.btn_refresh.setFixedHeight(30)
        self.btn_refresh.setStyleSheet("""
            QPushButton { background-color: #2196F3; color: white; border: none; border-radius: 4px; padding: 5px 15px; font-weight: bold; }
            QPushButton:hover { background-color: #1976D2; }
            QPushButton:pressed { background-color: #0D47A1; }
            QPushButton:disabled { background-color: #BDBDBD; color: #666; }
        """)
        self.btn_refresh.clicked.connect(self._refresh_all_data)
        header.addWidget(self.btn_refresh)
        main_layout.addLayout(header)

        # Вкладки
        tab_widget = QTabWidget()
        tab_widget.setDocumentMode(True)

        self.tabs['clients'] = ClientsTab(self.db)
        self.tabs['services'] = ServicesTab(self.db)
        self.tabs['employees'] = EmployeesTab(self.db)
        self.tabs['orders'] = OrdersTab(self.db)
        self.tabs['history'] = HistoryTab(self.db)
        self.tabs['reports'] = ReportsTab(self.db)

        tab_widget.addTab(self.tabs['clients'], "👥 Клиенты")
        tab_widget.addTab(self.tabs['services'], "🧴 Услуги")
        tab_widget.addTab(self.tabs['employees'], "👨‍🔧 Сотрудники")
        tab_widget.addTab(self.tabs['orders'], "📋 Заказы")
        tab_widget.addTab(self.tabs['history'], "📦 История")
        tab_widget.addTab(self.tabs['reports'], "📊 Отчёты")
        main_layout.addWidget(tab_widget)

    def _refresh_all_data(self):
        """Безопасная перезагрузка БД без зависаний"""
        try:
            self.btn_refresh.setEnabled(False)
            self.db.load()
            
            for tab in self.tabs.values():
                if hasattr(tab, 'refresh'):
                    tab.refresh()
                    
            QMessageBox.information(self, "✅ Успех", 
                f"База данных обновлена.\n"
                f"Клиентов: {len(self.db.clients)}\n"
                f"Сотрудников: {len(self.db.employees)}\n"
                f"Активных заказов: {len(self.db.orders)}")
        except FileNotFoundError:
            QMessageBox.warning(self, "Ошибка", "Файл RussianBlissDB.xml не найден!")
        except Exception as e:
            QMessageBox.critical(self, "Критическая ошибка", f"Не удалось обновить данные:\n{str(e)}")
        finally:
            self.btn_refresh.setEnabled(True)