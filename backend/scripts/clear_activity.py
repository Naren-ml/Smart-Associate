import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import (
    Attendance,
    Base,
    ChatMessage,
    Employee,
    SessionLocal,
    Task,
    TaskStatusEvent,
    WorkLog,
    clear_activity_records,
    engine,
)


def main():
    parser = argparse.ArgumentParser(
        description="Clear all staff activity, tasks, filing dates, chats, and attachments while preserving accounts."
    )
    parser.add_argument(
        "--confirm-clean-slate",
        action="store_true",
        help="Commit the deletion. Without this flag the command only previews row counts.",
    )
    args = parser.parse_args()

    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        counts = {
            "chat_messages": session.query(ChatMessage).count(),
            "task_status_events": session.query(TaskStatusEvent).count(),
            "work_logs": session.query(WorkLog).count(),
            "tasks_and_filing_dates": session.query(Task).count(),
            "attendance": session.query(Attendance).count(),
            "employee_accounts_preserved": session.query(Employee).count(),
        }
        print("Database:", engine.url.render_as_string(hide_password=True))
        print("Rows currently present:")
        for table_name, count in counts.items():
            print(f"  {table_name}: {count}")

        if not args.confirm_clean_slate:
            session.rollback()
            print("Dry run only. Re-run with --confirm-clean-slate after verifying the database and taking a backup.")
            return

        deleted = clear_activity_records(session)
        session.commit()
        print("Activity data cleared; employee accounts were preserved.")
        for table_name, count in deleted.items():
            print(f"  {table_name} deleted: {count}")
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    main()
