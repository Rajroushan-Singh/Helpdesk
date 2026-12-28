
from sqlalchemy import inspect, text

from src.helpdesk.api.database import engine


def migrate():

    inspector = inspect(engine)

    columns = [
        column["name"]
        for column in inspector.get_columns("tickets")
    ]

    if "escalation_result" not in columns:

        with engine.begin() as connection:

            connection.execute(
                text(
                    "ALTER TABLE tickets "
                    "ADD COLUMN escalation_result JSON"
                )
            )

        print("Added escalation_result column.")

    else:

        print("escalation_result column already exists.")


if __name__ == "__main__":
    migrate()
