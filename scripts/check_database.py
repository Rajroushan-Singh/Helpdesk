
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.api.database import SessionLocal
from src.helpdesk.api.models import Ticket


db = SessionLocal()

try:
    tickets = db.query(Ticket).order_by(
        Ticket.created_at.desc()
    ).all()

    print("\nSAVED HELPDESK TICKETS")
    print("=" * 60)

    for ticket in tickets:
        print("\nTicket ID:", ticket.ticket_id)
        print("Employee:", ticket.employee_id)
        print("Subject:", ticket.subject)
        print("Status:", ticket.status)

finally:
    db.close()
