
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.database.connection import Base, engine
from src.helpdesk.database.models import Ticket


def main():

    Base.metadata.create_all(bind=engine)

    print("Database initialized successfully!")
    print("Tickets table created successfully.")


if __name__ == "__main__":
    main()
