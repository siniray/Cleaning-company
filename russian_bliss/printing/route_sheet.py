from models import Client

def generate_html(employee_name: str, date: str, orders: list, clients: list, services: list) -> str:
    client_map = {c.id: c for c in clients}
    service_map = {s.id: s for s in services}

    rows = ""
    for o in sorted(orders, key=lambda x: x.time):
        # ✅ ИСПРАВЛЕНО: передаём 4 аргумента (id, name, phone, address) без email
        cli = client_map.get(o.client_id, Client(0, "Не найдено", "", ""))
        srvs = ", ".join([service_map[sid].name for sid in o.service_ids if sid in service_map])
        rows += f"""
        <tr>
          <td>{o.time}</td>
          <td>{cli.address}</td>
          <td>{cli.phone}</td>
          <td>{srvs}</td>
          <td>{o.note}</td>
        </tr>"""

    html = f"""
    <html><head><meta charset="utf-8">
    <style>
      body {{ font-family: 'Segoe UI', Arial, sans-serif; padding: 20px; }}
      h2 {{ margin-bottom: 5px; }}
      .header {{ border-bottom: 2px solid #333; padding-bottom: 10px; margin-bottom: 20px; }}
      table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
      th, td {{ border: 1px solid #444; padding: 8px; text-align: left; }}
      th {{ background-color: #f2f2f2; }}
      @media print {{ .no-print {{ display: none; }} }}
    </style>
    </head><body>
    <div class="header">
      <h2>Маршрутный лист мастера</h2>
      <p><strong>Сотрудник:</strong> {employee_name} | <strong>Дата:</strong> {date}</p>
    </div>
    <table>
      <tr><th>Время</th><th>Адрес</th><th>Телефон</th><th>Услуги</th><th>Примечание</th></tr>
      {rows}
    </table>
    <p class="no-print" style="margin-top:20px; color:#666; font-size:12px;">Сформировано системой «Русский Блеск»</p>
    </body></html>"""
    return html