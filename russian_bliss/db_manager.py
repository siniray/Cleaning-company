import os
import xml.etree.ElementTree as ET
from typing import List, Optional
from models import Client, Service, Employee, Order
import datetime

DB_PATH = "russian_bliss\RussianBlissDB.xml"

class DBManager:
    def __init__(self):
        self.db_path = DB_PATH
        self.clients: List[Client] = []
        self.services: List[Service] = []
        self.employees: List[Employee] = []
        self.orders: List[Order] = []
        self.history: List[Order] = []
        if not os.path.exists(DB_PATH):
            self._create_empty_db()
        self.load()
        

    def _create_empty_db(self):
        root = ET.Element("company")
        for tag in ("clients", "services", "employees", "orders", "history"):
            ET.SubElement(root, tag)
        ET.ElementTree(root).write(DB_PATH, encoding="utf-8", xml_declaration=True)

    def load(self):
        try:
            tree = ET.parse(DB_PATH)
            root = tree.getroot()
        except ET.ParseError:
            self._create_empty_db()
            tree = ET.parse(DB_PATH)
            root = tree.getroot()

        def safe_text(el, tag: str) -> str:
            child = el.find(tag)
            return child.text.strip() if child is not None and child.text else ""

        self.clients = []
        clients_el = root.find("clients")
        if clients_el is not None:
            for c in clients_el:
                self.clients.append(Client(
                    int(c.get("id", 0)),
                    safe_text(c, "name"),
                    c.get("phone", ""),
                    safe_text(c, "address")
                ))

        self.services = []
        services_el = root.find("services")
        if services_el is not None:
            for s in services_el:
                self.services.append(Service(int(s.get("id", 0)), s.get("name", ""), float(s.get("price", 0)), int(s.get("duration_min", 0))))

        self.employees = []
        employees_el = root.find("employees")
        if employees_el is not None:
            for e in employees_el:
                self.employees.append(Employee(int(e.get("id", 0)), e.get("name", ""), e.get("position", ""), e.get("phone", "")))

        def parse_orders(element):
            res = []
            if element is None: return res
            for o in element:
                s_ids = []
                srvs = o.find("services")
                if srvs is not None:
                    s_ids = [int(s.text) for s in srvs.findall("service_id") if s.text]
                res.append(Order(int(o.get("id", 0)), int(o.get("client_id", 0)), int(o.get("employee_id", 0)), s_ids, safe_text(o, "date"), safe_text(o, "time"), safe_text(o, "address"), safe_text(o, "note"), o.get("status", "new"), float(o.get("total", 0)), o.get("created_at", ""), o.get("completed_at")))
            return res

        self.orders = parse_orders(root.find("orders"))
        self.history = parse_orders(root.find("history"))

    def _save(self):
        root = ET.Element("company")
        for tag in ("clients", "services", "employees", "orders", "history"):
            ET.SubElement(root, tag)

        for c in self.clients:
            el = ET.SubElement(root.find("clients"), "client", id=str(c.id), phone=c.phone)
            ET.SubElement(el, "name").text = c.name
            ET.SubElement(el, "address").text = c.address

        for s in self.services:
            ET.SubElement(root.find("services"), "service", id=str(s.id), name=s.name, price=str(s.price), duration_min=str(s.duration_min))

        for e in self.employees:
            ET.SubElement(root.find("employees"), "employee", id=str(e.id), name=e.name, position=e.position, phone=e.phone)

        def save_orders(target, orders):
            for o in orders:
                el = ET.SubElement(target, "order", id=str(o.id), client_id=str(o.client_id),
                                   employee_id=str(o.employee_id), status=o.status, total=str(o.total),
                                   created_at=o.created_at or "", completed_at=o.completed_at or "")
                ET.SubElement(el, "date").text = o.date
                ET.SubElement(el, "time").text = o.time
                ET.SubElement(el, "address").text = o.address
                ET.SubElement(el, "note").text = o.note
                srvs = ET.SubElement(el, "services")
                for sid in o.service_ids:
                    ET.SubElement(srvs, "service_id").text = str(sid)

        save_orders(root.find("orders"), self.orders)
        save_orders(root.find("history"), self.history)

        ET.indent(root, space="  ", level=0)
        tmp = f"{DB_PATH}.tmp"
        ET.ElementTree(root).write(tmp, encoding="utf-8", xml_declaration=True)
        os.replace(tmp, DB_PATH)

    def _next_id(self, collection_name: str) -> int:
        if collection_name == "clients": return max([c.id for c in self.clients], default=0) + 1
        if collection_name == "services": return max([s.id for s in self.services], default=0) + 1
        if collection_name == "employees": return max([e.id for e in self.employees], default=0) + 1
        return max([o.id for o in self.orders + self.history], default=0) + 1

    def add_client(self, c: Client):
        c.id = self._next_id("clients"); self.clients.append(c); self._save(); return c
    def update_client(self, c: Client):
        for i, old in enumerate(self.clients):
            if old.id == c.id: self.clients[i] = c; self._save(); return
    def delete_client(self, cid: int):
        if self.is_referenced_in_active(cid, "client"): raise ValueError("У клиента есть активные заказы!")
        self.clients = [c for c in self.clients if c.id != cid]; self._save()

    def add_service(self, s: Service):
        s.id = self._next_id("services"); self.services.append(s); self._save(); return s
    def update_service(self, s: Service):
        for i, old in enumerate(self.services):
            if old.id == s.id: self.services[i] = s; self._save(); return
    def delete_service(self, sid: int):
        if self.is_referenced_in_active(sid, "service"): raise ValueError("Услуга используется в активных заказах!")
        self.services = [s for s in self.services if s.id != sid]; self._save()

    def add_employee(self, e: Employee):
        e.id = self._next_id("employees"); self.employees.append(e); self._save(); return e
    def update_employee(self, e: Employee):
        for i, old in enumerate(self.employees):
            if old.id == e.id: self.employees[i] = e; self._save(); return
    def delete_employee(self, eid: int):
        if self.is_referenced_in_active(eid, "employee"): raise ValueError("У сотрудника есть активные заказы!")
        self.employees = [e for e in self.employees if e.id != eid]; self._save()

    def add_order(self, o: Order):
        o.id = self._next_id("orders"); o.total = sum(s.price for s in self.services if s.id in o.service_ids)
        self.orders.append(o); self._save(); return o
    def update_order(self, o: Order):
        o.total = sum(s.price for s in self.services if s.id in o.service_ids)
        for i, old in enumerate(self.orders):
            if old.id == o.id: self.orders[i] = o; self._save(); return
    def change_status(self, oid: int, new_status: str):
        for o in self.orders:
            if o.id == oid:
                o.status = new_status
                if new_status == "completed":
                    o.completed_at = datetime.datetime.now().isoformat()
                    self.history.append(o); self.orders.remove(o)
                self._save(); return

    def is_referenced_in_active(self, entity_id: int, entity_type: str) -> bool:
        for o in self.orders:
            if o.status in ("new", "in_progress"):
                if entity_type == "client" and o.client_id == entity_id: return True
                if entity_type == "employee" and o.employee_id == entity_id: return True
                if entity_type == "service" and entity_id in o.service_ids: return True
        return False

    def get_orders_for_route(self, employee_id: int, date: str) -> List[Order]:
        return sorted([o for o in self.orders if o.employee_id == employee_id and o.date == date], key=lambda x: x.time)