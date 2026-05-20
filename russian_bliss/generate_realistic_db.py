"""
Генератор БД для «Русский Блеск» — ФИКС выручки
• Даты истории заказов в диапазоне 10.05–20.05.2026
"""

import random
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

DB_PATH = "RussianBlissD.xml"

# === Словари данных (те же) ===
SURNAMES_M = ["Иванов","Петров","Сидоров","Кузнецов","Попов","Васильев","Соколов","Михайлов","Новиков","Федоров","Морозов","Волков","Алексеев","Лебедев","Семенов","Егоров","Павлов","Козлов","Степанов","Николаев"]
SURNAMES_F = [s[:-2]+("ова" if s.endswith("ов") else "ева") for s in SURNAMES_M]
FIRST_NAMES_M = ["Александр","Дмитрий","Сергей","Алексей","Андрей","Иван","Михаил","Владимир","Николай","Евгений","Максим","Артем","Роман","Павел","Игорь"]
FIRST_NAMES_F = ["Анна","Мария","Елена","Ольга","Татьяна","Наталья","Светлана","Ирина","Екатерина","Юлия","Анастасия","Виктория","Александра","Дарья","Полина"]
PATRONYMICS_M = ["Александрович","Дмитриевич","Сергеевич","Алексеевич","Андреевич","Иванович","Михайлович","Владимирович","Николаевич","Евгеньевич"]
PATRONYMICS_F = [p[:-4]+("овна" if p.endswith("ович") else "евна") for p in PATRONYMICS_M]
STREETS = ["Ленина","Мира","Гагарина","Пушкина","Чехова","Садовая","Кирова","Советская","Победы","Строителей","Набережная","Чкалова","Пролетарская","Октябрьская","Молодежная"]
SERVICES_BASE = [("Генеральная уборка",3500,180),("Поддерживающая",1500,90),("Мытьё окон",2000,120),("Химчистка дивана",2500,60),("Мытьё пола",1200,45),("Уборка после ремонта",5000,240),("Глажка белья",800,60),("Чистка ковров",1800,90),("Мытьё посуды",500,30),("Уборка балкона",900,45),("Очистка вытяжки",1100,40),("Мытьё люстры",700,30),("Дезинфекция санузла",1000,30),("Полировка мебели",1300,60),("Уборка гаража",2200,120),("Чистка швов плитки",1500,90),("Мытьё холодильника",600,20),("Уборка террасы",1400,60),("Сортировка вещей",1800,120),("Экспресс-уборка",1000,45)]
POSITIONS = ["Клинер","Мастер-универсал","Старший мастер","Специалист по химчистке","Координатор выходов","Специалист по окнам"]

def gen_phone(): return f"+79{random.randint(10,99)}{random.randint(100,999)}{random.randint(10,99)}{random.randint(10,99)}"
def gen_address(): return f"г. Москва, {'ул.' if random.random()>0.3 else 'пр.'} {random.choice(STREETS)}, д. {random.randint(1,150)}, кв. {random.randint(1,250)}"

def gen_client(i):
    m = random.random()>0.45
    s = random.choice(SURNAMES_M if m else SURNAMES_F)
    n = random.choice(FIRST_NAMES_M if m else FIRST_NAMES_F)
    p = random.choice(PATRONYMICS_M if m else PATRONYMICS_F)
    return {"id":i, "name":f"{s} {n} {p}", "phone":gen_phone(), "addr":gen_address()}

def gen_service(i):
    b = SERVICES_BASE[(i-1)%len(SERVICES_BASE)]
    return {"id":i, "name":b[0], "price":b[1]+random.randint(-150,300), "dur":b[2]+random.randint(-10,20)}

def gen_employee(i):
    m = random.random()>0.5
    s = random.choice(SURNAMES_M if m else SURNAMES_F)
    n = random.choice(FIRST_NAMES_M if m else FIRST_NAMES_F)
    p = random.choice(PATRONYMICS_M if m else PATRONYMICS_F)
    return {"id":i, "name":f"{s} {n} {p}", "pos":random.choice(POSITIONS), "phone":gen_phone()}

def generate_db():
    random.seed(42)
    root = ET.Element("company")
    
    clients_el = ET.SubElement(root, "clients")
    clients = [gen_client(i) for i in range(1, 101)]
    for c in clients:
        el = ET.SubElement(clients_el, "client", id=str(c["id"]), phone=c["phone"])
        ET.SubElement(el, "name").text = c["name"]
        ET.SubElement(el, "address").text = c["addr"]

    services_el = ET.SubElement(root, "services")
    services = [gen_service(i) for i in range(1, 101)]
    for s in services:
        ET.SubElement(services_el, "service", id=str(s["id"]), name=s["name"], 
                     price=str(max(300, s["price"])), duration_min=str(max(20, s["dur"])))

    employees_el = ET.SubElement(root, "employees")
    employees = [gen_employee(i) for i in range(1, 16)]
    for e in employees:
        ET.SubElement(employees_el, "employee", id=str(e["id"]), name=e["name"], 
                     position=e["pos"], phone=e["phone"])

    start_date = datetime(2026, 5, 10)
    notes = ["", "Позвонить за час", "Есть собака", "Дети дома", "Ключи у консьержа", "После ремонта", "Эко-средства"]
    oid = 1

    orders_el = ET.SubElement(root, "orders")
    for day in range(11):
        cur_date = start_date + timedelta(days=day)
        for emp in employees:
            for _ in range(random.randint(2, 4)):
                cl = random.choice(clients)
                srvs = random.sample(services, random.randint(1, 3))
                total = round(sum(s["price"] for s in srvs), 2)
                h, m = random.randint(9, 19), random.choice(["00", "30"])
                
                el = ET.SubElement(orders_el, "order", id=str(oid), client_id=str(cl["id"]),
                                  employee_id=str(emp["id"]), status=random.choice(["new","in_progress","new","cancelled"]),
                                  total=str(total), created_at=cur_date.strftime("%Y-%m-%dT%H:%M:%S"), completed_at="")
                ET.SubElement(el, "date").text = cur_date.strftime("%Y-%m-%d")
                ET.SubElement(el, "time").text = f"{h}:{m}"
                ET.SubElement(el, "address").text = cl["addr"]
                ET.SubElement(el, "note").text = random.choice(notes)
                s_tag = ET.SubElement(el, "services")
                for s in srvs: ET.SubElement(s_tag, "service_id").text = str(s["id"])
                oid += 1

    history_el = ET.SubElement(root, "history")
    hid = 1
    for day in range(11):
        cur_date = start_date + timedelta(days=day)
        for emp in employees:
            for _ in range(random.randint(2, 4)):
                cl = random.choice(clients)
                srvs = random.sample(services, random.randint(1, 3))
                total = round(sum(s["price"] for s in srvs), 2)
                h, m = random.randint(9, 17), random.choice(["00", "30"])
                created = cur_date - timedelta(hours=5)
                completed = cur_date + timedelta(hours=3)

                el = ET.SubElement(history_el, "order", id=str(hid), client_id=str(cl["id"]),
                                  employee_id=str(emp["id"]), status="completed", total=str(total),
                                  created_at=created.strftime("%Y-%m-%dT%H:%M:%S"), completed_at=completed.strftime("%Y-%m-%dT%H:%M:%S"))
                ET.SubElement(el, "date").text = cur_date.strftime("%Y-%m-%d")
                ET.SubElement(el, "time").text = f"{h}:{m}"
                ET.SubElement(el, "address").text = cl["addr"]
                ET.SubElement(el, "note").text = random.choice(notes)
                s_tag = ET.SubElement(el, "services")
                for s in srvs: ET.SubElement(s_tag, "service_id").text = str(s["id"])
                hid += 1

    ET.indent(root, space="  ", level=0)
    ET.ElementTree(root).write(DB_PATH, encoding="utf-8", xml_declaration=True)
    print(f"   БД создана: 100 клиентов, 100 услуг, 15 сотрудников")
    print(f"   Активных заказов: {oid-1}")
    print(f"   Завершённых заказов (история): {hid-1} — даты в диапазоне 10.05–20.05.2026")
    print(f"   Выручка за период теперь будет считаться корректно!")

if __name__ == "__main__":
    generate_db()