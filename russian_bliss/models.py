from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

@dataclass
class Client:
    id: int
    name: str
    phone: str
    address: str

@dataclass
class Service:
    id: int
    name: str
    price: float
    duration_min: int

@dataclass
class Employee:
    id: int
    name: str
    position: str
    phone: str

@dataclass
class Order:
    id: int
    client_id: int
    employee_id: int
    service_ids: List[int] = field(default_factory=list)
    date: str = ""
    time: str = ""
    address: str = ""
    note: str = ""
    status: str = "new"
    total: float = 0.0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None