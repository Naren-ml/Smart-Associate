import csv
import io
import asyncio
from datetime import datetime, timezone

import pytest
from fastapi import HTTPException
from fastapi.responses import Response
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import main as app_main
from app.main import (
    Attendance,
    Base,
    ChatMessage,
    ChatGroup,
    ChatGroupCreateRequest,
    ChatGroupMember,
    Employee,
    GroupChatMessage,
    MarkChatReadRequest,
    LoginRequest,
    StaffCreateRequest,
    StaffUpdateRequest,
    Task,
    TaskStatusEvent,
    TaskStatusUpdateRequest,
    WorkLog,
    WorkLogCreateRequest,
    admin_delete_chat_message,
    admin_delete_chat_conversation,
    admin_list_chat_messages,
    create_staff_account,
    create_chat_group,
    create_work_log,
    download_staff_audit_report,
    download_individual_staff_audit_report,
    get_dashboard_overview,
    get_chat_unread_count,
    get_individual_staff_report,
    list_chat_messages,
    list_chat_groups,
    list_group_chat_messages,
    list_staff_chat_contacts,
    list_staff_accounts,
    list_work_logs,
    login,
    mark_direct_chat_read,
    mark_group_chat_read,
    password_hasher,
    get_today_date_str,
    clear_activity_records,
    send_chat_message,
    send_group_chat_message,
    update_staff_account,
    update_task_status,
)


@pytest.fixture
def api():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(engine)
    db = testing_session()
    staff = Employee(
        name="Staff One",
        user_id="STAFF01",
        email="staff@example.test",
        password_hash=password_hasher.hash("staff-password"),
        role="staff",
    )
    admin = Employee(
        name="Admin One",
        user_id="ADMIN01",
        email="admin@example.test",
        password_hash=password_hasher.hash("admin-password"),
        role="admin",
    )
    db.add_all([staff, admin])
    db.commit()
    db.refresh(staff)
    db.refresh(admin)
    yield db, staff, admin
    db.close()
    engine.dispose()


def test_admin_creates_and_manages_accounts_by_user_id(api):
    db, staff, admin = api
    with pytest.raises(HTTPException) as forbidden:
        list_staff_accounts(staff, db)
    assert forbidden.value.status_code == 403
    manager = Employee(
        name="Manager One",
        user_id="MANAGER01",
        email="manager@example.test",
        password_hash=password_hasher.hash("manager-password"),
        role="manager",
    )
    db.add(manager)
    db.commit()
    with pytest.raises(HTTPException) as manager_forbidden:
        create_staff_account(
            StaffCreateRequest(
                name="Unauthorized Account",
                user_id="UNAUTHORIZED",
                password="unauthorized-password",
            ),
            manager,
            db,
        )
    assert manager_forbidden.value.status_code == 403

    created = create_staff_account(
        StaffCreateRequest(
            name="New Associate",
            user_id="associate-02",
            password="new-staff-password",
            role="staff",
        ),
        admin,
        db,
    )["employee"]
    assert created["user_id"] == "ASSOCIATE-02"
    assert created["email"] is None
    assert login(
        LoginRequest(user_id="associate-02", password="new-staff-password"),
        db,
    )["user"]["id"] == created["id"]

    updated = update_staff_account(
        created["id"],
        StaffUpdateRequest(password="changed-staff-password", is_active=False),
        admin,
        db,
    )["employee"]
    assert updated["is_active"] is False
    with pytest.raises(HTTPException) as inactive:
        login(LoginRequest(user_id="ASSOCIATE-02", password="changed-staff-password"), db)
    assert inactive.value.status_code == 401


def test_last_active_admin_cannot_be_disabled(api):
    db, _, admin = api
    with pytest.raises(HTTPException) as error:
        update_staff_account(
            admin.id,
            StaffUpdateRequest(is_active=False),
            admin,
            db,
        )
    assert error.value.status_code == 400


def test_work_logs_are_personal_and_admin_report_combines_audit_data(api):
    db, staff, admin = api
    work_date = get_today_date_str()
    task = Task(
        title="Quarterly GST review",
        description="Review the filing package",
        category="GST",
        priority="High",
        status="In Progress",
        assigned_to=staff.id,
        assigned_by=admin.id,
        due_date=work_date,
        created_at=datetime(2026, 3, 1, tzinfo=timezone.utc),
        updated_at=datetime(2026, 3, 4, 12, tzinfo=timezone.utc),
        completed_at=None,
    )
    db.add(task)
    db.add(Attendance(
        employee_id=staff.id,
        date=work_date,
        check_in=datetime(2026, 3, 4, 4, tzinfo=timezone.utc),
        check_out=datetime(2026, 3, 4, 12, 30, tzinfo=timezone.utc),
        total_minutes=510,
        status="present",
    ))
    db.commit()
    update_task_status(
        task.id,
        TaskStatusUpdateRequest(status="Completed"),
        staff,
        db,
    )

    work_log = create_work_log(
        WorkLogCreateRequest(
            work_date=work_date,
            description='=HYPERLINK("https://example.test")',
            minutes_spent=75,
            task_id=task.id,
        ),
        staff,
        db,
    )
    assert work_log["record"]["task_title"] == task.title
    assert list_work_logs(None, None, 100, staff, db)["count"] == 1

    response = download_staff_audit_report(work_date, work_date, admin, db)
    assert isinstance(response, Response)
    assert response.headers["content-type"].startswith("text/csv")
    report_rows = list(csv.DictReader(io.StringIO(response.body.decode("utf-8"))))
    assert len(report_rows) == 1
    assert report_rows[0]["Working Minutes"] == "510"
    assert report_rows[0]["Completed Tasks"] == task.title
    assert report_rows[0]["Work Done"].startswith("'=")

    update_task_status(task.id, TaskStatusUpdateRequest(status="In Progress"), staff, db)
    reopened_report = download_staff_audit_report(work_date, work_date, admin, db)
    reopened_row = next(csv.DictReader(io.StringIO(reopened_report.body.decode("utf-8"))))
    assert reopened_row["Completed Tasks"] == task.title

    with pytest.raises(HTTPException) as forbidden:
        download_staff_audit_report(work_date, work_date, staff, db)
    assert forbidden.value.status_code == 403


def test_staff_cannot_log_work_against_another_employees_task(api):
    db, staff, admin = api
    other_staff = Employee(
        name="Staff Two",
        user_id="STAFF02",
        email="staff2@example.test",
        password_hash=password_hasher.hash("other-password"),
        role="staff",
    )
    db.add(other_staff)
    db.flush()
    task = Task(
        title="Private task",
        category="Audit",
        priority="Medium",
        assigned_to=other_staff.id,
        assigned_by=admin.id,
    )
    db.add(task)
    db.commit()

    with pytest.raises(HTTPException) as error:
        create_work_log(
            WorkLogCreateRequest(description="Attempt to log another person's work", task_id=task.id),
            staff,
            db,
        )
    assert error.value.status_code == 404


def test_admin_dashboard_overview_uses_live_accounts_attendance_and_filings(api):
    db, staff, admin = api
    today = get_today_date_str()
    db.add(Attendance(
        employee_id=staff.id,
        date=today,
        check_in=datetime.now(timezone.utc),
        status="present",
    ))
    db.add(Task(
        title="GST filing due today",
        category="GST",
        priority="High",
        status="Pending",
        assigned_to=staff.id,
        assigned_by=admin.id,
        due_date=today,
    ))
    db.add(Task(
        title="Completed TDS filing",
        category="TDS",
        priority="Medium",
        status="Completed",
        assigned_to=staff.id,
        assigned_by=admin.id,
        due_date=today,
    ))
    db.commit()

    overview = get_dashboard_overview(today[:7], admin, db)
    assert overview["total_associates"] == 1
    assert overview["associates_present"] == 1
    assert overview["filings_due"] == 1
    assert [event["title"] for event in overview["calendar_events"]] == [
        "Completed TDS filing",
        "GST filing due today",
    ]

    staff_overview = get_dashboard_overview(today[:7], staff, db)
    assert staff_overview["total_associates"] is None
    assert staff_overview["associates_present"] is None
    assert staff_overview["filings_due"] == 1
    assert [event["title"] for event in staff_overview["calendar_events"]] == [
        "Completed TDS filing",
        "GST filing due today",
    ]
    with pytest.raises(HTTPException) as invalid_month:
        get_dashboard_overview("2026-13", admin, db)
    assert invalid_month.value.status_code == 422


def test_admin_individual_report_is_date_wise_and_private(api):
    db, staff, admin = api
    work_date = get_today_date_str()
    task = Task(
        title="Review GST submission",
        category="GST",
        priority="High",
        status="Completed",
        assigned_to=staff.id,
        assigned_by=admin.id,
        completed_at=datetime.now(timezone.utc),
    )
    db.add(task)
    db.flush()
    db.add(Attendance(
        employee_id=staff.id,
        date=work_date,
        check_in=datetime.now(timezone.utc),
        check_out=datetime.now(timezone.utc),
        total_minutes=420,
        status="present",
        notes="Client review completed",
    ))
    db.add(WorkLog(
        employee_id=staff.id,
        work_date=work_date,
        description="Prepared and reviewed filing documents",
        minutes_spent=90,
        task_id=task.id,
    ))
    db.commit()

    report = get_individual_staff_report(
        staff.id,
        work_date,
        work_date,
        admin,
        db,
    )
    assert report["employee"]["user_id"] == staff.user_id
    assert len(report["records"]) == 1
    record = report["records"][0]
    assert record["attendance_minutes"] == 420
    assert record["work_minutes"] == 90
    assert "Client review completed" in record["work_done"]
    assert "Prepared and reviewed filing documents" in record["work_done"]
    assert record["completed_tasks"] == ["Review GST submission"]
    assert report["pending_tasks"] == []

    with pytest.raises(HTTPException) as forbidden:
        get_individual_staff_report(staff.id, work_date, work_date, staff, db)
    assert forbidden.value.status_code == 403


def test_individual_report_csv_includes_profile_activity_and_pending_tasks(api):
    db, staff, admin = api
    work_date = get_today_date_str()
    db.add_all([
        Task(
            title="Completed filing",
            category="GST",
            priority="High",
            status="Completed",
            assigned_to=staff.id,
            assigned_by=admin.id,
            completed_at=datetime.now(timezone.utc),
        ),
        Task(
            title="Pending audit review",
            description="Review the supporting documents",
            category="Audit",
            priority="Medium",
            status="In Progress",
            assigned_to=staff.id,
            assigned_by=admin.id,
            due_date=work_date,
        ),
        Attendance(
            employee_id=staff.id,
            date=work_date,
            check_in=datetime.now(timezone.utc),
            check_out=datetime.now(timezone.utc),
            total_minutes=420,
            status="present",
        ),
        WorkLog(
            employee_id=staff.id,
            work_date=work_date,
            description="Prepared audit schedules",
            minutes_spent=45,
        ),
    ])
    db.commit()

    report = get_individual_staff_report(staff.id, work_date, work_date, admin, db)
    assert report["pending_tasks"] == [{
        "title": "Pending audit review",
        "status": "In Progress",
        "due_date": work_date,
        "description": "Review the supporting documents",
    }]

    response = download_individual_staff_audit_report(staff.id, work_date, work_date, admin, db)
    rows = list(csv.DictReader(io.StringIO(response.body.decode("utf-8"))))
    assert rows[0]["User ID"] == staff.user_id
    assert rows[0]["Name"] == staff.name
    assert rows[0]["Role"] == staff.role
    daily = next(row for row in rows if row["Record Type"] == "Daily activity")
    assert daily["Check-in"]
    assert daily["Check-out"]
    assert daily["Work Logs"] == "Prepared audit schedules"
    assert daily["Completed Tasks"] == "Completed filing"
    pending = next(row for row in rows if row["Record Type"] == "Pending task")
    assert pending["Pending Task"] == "Pending audit review"
    assert pending["Pending Task Status"] == "In Progress"


def test_database_url_requires_durable_url_on_render_and_uses_psycopg(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        app_main.resolve_database_url(None, render_environment=True)
    with pytest.raises(RuntimeError, match="persistent PostgreSQL"):
        app_main.resolve_database_url("sqlite:////tmp/ephemeral.db", render_environment=True)
    with pytest.raises(RuntimeError, match="must use PostgreSQL"):
        app_main.resolve_database_url("mysql://user:pass@host/db", render_environment=True)
    postgres_url = app_main.resolve_database_url("postgres://user:pass@host/db")
    assert postgres_url == "postgresql+psycopg://user:pass@host/db"
    postgres_engine = create_engine(postgres_url)
    assert postgres_engine.dialect.driver == "psycopg"
    postgres_engine.dispose()


def test_staff_and_activity_data_survive_database_restart(tmp_path):
    database_path = tmp_path / "persistent.sqlite3"
    database_url = f"sqlite:///{database_path.as_posix()}"
    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)
    db = session_factory()
    staff = Employee(
        name="Persistent Staff",
        user_id="PERSIST01",
        email="persistent@example.test",
        password_hash="stored-password-hash",
        role="staff",
    )
    admin = Employee(
        name="Persistent Admin",
        user_id="PERSISTADMIN",
        email="persistent-admin@example.test",
        password_hash="admin-password-hash",
        role="admin",
    )
    db.add_all([staff, admin])
    db.commit()
    task = Task(
        title="Persistent filing task",
        category="GST",
        priority="High",
        status="Pending",
        assigned_to=staff.id,
        assigned_by=admin.id,
    )
    db.add(task)
    db.flush()
    db.add_all([
        Attendance(
            employee_id=staff.id,
            date=get_today_date_str(),
            check_in=datetime.now(timezone.utc),
            status="present",
        ),
        WorkLog(
            employee_id=staff.id,
            work_date=get_today_date_str(),
            description="Persistent work note",
            task_id=task.id,
        ),
        ChatMessage(
            sender_id=admin.id,
            recipient_id=staff.id,
            body="Persistent chat",
            file_name="proof.txt",
            file_data=b"persisted attachment",
        ),
    ])
    db.flush()
    persisted_group = ChatGroup(name="Persistent Team", created_by=admin.id)
    db.add(persisted_group)
    db.flush()
    db.add_all([
        ChatGroupMember(group_id=persisted_group.id, employee_id=admin.id),
        ChatGroupMember(group_id=persisted_group.id, employee_id=staff.id),
        GroupChatMessage(
            group_id=persisted_group.id,
            sender_id=admin.id,
            body="Persistent announcement",
            is_announcement=True,
        ),
    ])
    db.commit()
    persisted_group_id = persisted_group.id
    db.close()
    engine.dispose()

    restarted_engine = create_engine(database_url)
    restarted_db = sessionmaker(bind=restarted_engine)()
    persisted_staff = restarted_db.query(Employee).filter_by(user_id="PERSIST01").one()
    assert persisted_staff.password_hash == "stored-password-hash"
    assert restarted_db.query(Attendance).filter_by(employee_id=persisted_staff.id).count() == 1
    assert restarted_db.query(WorkLog).filter_by(employee_id=persisted_staff.id).one().description == "Persistent work note"
    assert restarted_db.query(Task).filter_by(assigned_to=persisted_staff.id).one().title == "Persistent filing task"
    persisted_chat = restarted_db.query(ChatMessage).one()
    assert persisted_chat.body == "Persistent chat"
    assert persisted_chat.file_data == b"persisted attachment"
    restarted_group_message = restarted_db.query(GroupChatMessage).filter_by(
        group_id=persisted_group_id
    ).one()
    assert restarted_group_message.body == "Persistent announcement"
    assert restarted_group_message.is_announcement is True
    assert restarted_db.query(ChatGroupMember).filter_by(
        group_id=persisted_group_id
    ).count() == 2
    restarted_db.close()
    restarted_engine.dispose()


class UploadStub:
    def __init__(self, filename, content):
        import io

        self.filename = filename
        self.content = io.BytesIO(content)

    async def read(self, size=-1):
        return self.content.read(size)


def test_chat_files_are_private_and_admin_can_manage_staff_conversations(api):
    db, staff, admin = api
    created = asyncio.run(send_chat_message(
        recipient_id=staff.id,
        body="Please review this file.",
        file=UploadStub("review.pdf", b"sample pdf bytes"),
        employee=admin,
        db=db,
    ))
    message = created["record"]
    assert message["attachment"]["file_name"] == "review.pdf"
    assert message["sender_id"] == admin.id
    assert message["sender_user_id"] == admin.user_id
    assert message["sender_role"] == "admin"

    staff_messages = list_chat_messages(admin.id, 100, staff, db)["messages"]
    assert len(staff_messages) == 1
    assert staff_messages[0]["body"] == "Please review this file."
    assert list_staff_chat_contacts(staff.id, admin, db)["contacts"][0]["id"] == admin.id
    assert [contact["id"] for contact in list_staff_chat_contacts(admin.id, admin, db)["contacts"]] == [staff.id]
    assert admin_list_chat_messages(staff.id, admin.id, 500, admin, db)["messages"][0]["id"] == message["id"]

    with pytest.raises(HTTPException) as forbidden:
        admin_delete_chat_message(staff.id, message["id"], staff, db)
    assert forbidden.value.status_code == 403

    admin_delete_chat_message(staff.id, message["id"], admin, db)
    assert list_chat_messages(admin.id, 100, staff, db)["messages"] == []

    asyncio.run(send_chat_message(
        recipient_id=staff.id,
        body="Conversation to clear.",
        file=None,
        employee=admin,
        db=db,
    ))
    admin_delete_chat_conversation(staff.id, admin.id, admin, db)
    assert list_chat_messages(admin.id, 100, staff, db)["messages"] == []

    with pytest.raises(HTTPException) as unsupported:
        asyncio.run(send_chat_message(
            recipient_id=staff.id,
            body="",
            file=UploadStub("unsafe.exe", b"no"),
            employee=admin,
            db=db,
        ))
    assert unsupported.value.status_code == 415


def test_direct_chat_sender_identity_and_unread_read_cursors(api):
    db, staff, admin = api
    admin_message = asyncio.run(send_chat_message(
        recipient_id=staff.id,
        body="Admin message",
        file=None,
        employee=admin,
        db=db,
    ))["record"]
    assert admin_message["sender_id"] == admin.id
    assert admin_message["sender_user_id"] == admin.user_id
    assert admin_message["sender_role"] == "admin"
    assert get_chat_unread_count(staff, db)["total"] == 1
    assert get_chat_unread_count(admin, db)["total"] == 0

    mark_direct_chat_read(
        admin.id,
        MarkChatReadRequest(message_id=admin_message["id"]),
        staff,
        db,
    )
    assert get_chat_unread_count(staff, db)["total"] == 0

    staff_message = asyncio.run(send_chat_message(
        recipient_id=admin.id,
        body="Staff reply",
        file=None,
        employee=staff,
        db=db,
    ))["record"]
    assert staff_message["sender_id"] == staff.id
    assert staff_message["sender_user_id"] == staff.user_id
    assert staff_message["sender_role"] == "staff"
    assert get_chat_unread_count(admin, db)["direct"] == 1

    mark_direct_chat_read(
        staff.id,
        MarkChatReadRequest(message_id=staff_message["id"]),
        admin,
        db,
    )
    assert get_chat_unread_count(admin, db)["total"] == 0


def test_admin_groups_support_member_chat_and_admin_announcements(api):
    db, staff, admin = api
    outsider = Employee(
        name="Outside Staff",
        user_id="OUTSIDE01",
        email="outside@example.test",
        password_hash=password_hasher.hash("outside-password"),
        role="staff",
    )
    db.add(outsider)
    db.commit()

    created = create_chat_group(
        ChatGroupCreateRequest(name="Tax Team", member_ids=[staff.id]),
        admin,
        db,
    )["group"]
    group_id = created["id"]
    assert created["member_count"] == 2
    assert [group["name"] for group in list_chat_groups(staff, db)["groups"]] == ["Tax Team"]
    assert list_chat_groups(outsider, db)["groups"] == []

    announcement = send_group_chat_message(
        group_id,
        app_main.GroupChatMessageRequest(
            body="All hands at 10 AM.",
            is_announcement=True,
        ),
        admin,
        db,
    )["record"]
    assert announcement["is_announcement"] is True
    assert announcement["sender_id"] == admin.id
    assert announcement["sender_user_id"] == admin.user_id
    assert announcement["sender_role"] == "admin"
    assert get_chat_unread_count(staff, db)["groups"] == 1
    mark_group_chat_read(
        group_id,
        MarkChatReadRequest(message_id=announcement["id"]),
        staff,
        db,
    )
    assert get_chat_unread_count(staff, db)["total"] == 0

    reply = send_group_chat_message(
        group_id,
        app_main.GroupChatMessageRequest(body="Acknowledged."),
        staff,
        db,
    )["record"]
    assert reply["is_announcement"] is False
    assert get_chat_unread_count(admin, db)["groups"] == 1
    mark_group_chat_read(
        group_id,
        MarkChatReadRequest(message_id=reply["id"]),
        admin,
        db,
    )
    assert get_chat_unread_count(admin, db)["total"] == 0
    assert [message["body"] for message in list_group_chat_messages(group_id, 200, staff, db)["messages"]] == [
        "All hands at 10 AM.",
        "Acknowledged.",
    ]

    with pytest.raises(HTTPException) as announcement_forbidden:
        send_group_chat_message(
            group_id,
            app_main.GroupChatMessageRequest(body="Unauthorized broadcast", is_announcement=True),
            staff,
            db,
        )
    assert announcement_forbidden.value.status_code == 403

    with pytest.raises(HTTPException) as membership_forbidden:
        list_group_chat_messages(group_id, 200, outsider, db)
    assert membership_forbidden.value.status_code == 404

    with pytest.raises(HTTPException) as create_forbidden:
        create_chat_group(
            ChatGroupCreateRequest(name="Unauthorized", member_ids=[staff.id]),
            staff,
            db,
        )
    assert create_forbidden.value.status_code == 403


def test_clean_slate_removes_activity_and_chats_but_preserves_accounts(api):
    db, staff, admin = api
    task = Task(
        title="Historical task",
        category="GST",
        priority="Medium",
        assigned_to=staff.id,
        assigned_by=admin.id,
    )
    db.add(task)
    db.flush()
    db.add_all([
        Attendance(
            employee_id=staff.id,
            date=get_today_date_str(),
            check_in=datetime.now(timezone.utc),
            status="present",
        ),
        WorkLog(
            employee_id=staff.id,
            work_date=get_today_date_str(),
            description="Historical work",
            task_id=task.id,
        ),
        TaskStatusEvent(
            task_id=task.id,
            task_title=task.title,
            employee_id=staff.id,
            changed_by=admin.id,
            from_status="Pending",
            to_status="Completed",
        ),
        ChatMessage(
            sender_id=admin.id,
            recipient_id=staff.id,
            body="Historical message",
            file_name="history.txt",
            file_media_type="text/plain",
            file_size=4,
            file_data=b"data",
        ),
    ])
    db.commit()

    deleted = clear_activity_records(db)
    db.commit()

    assert deleted == {
        "chat_read_states": 0,
        "group_chat_messages": 0,
        "chat_group_members": 0,
        "chat_groups": 0,
        "chat_messages": 1,
        "task_status_events": 1,
        "work_logs": 1,
        "tasks": 1,
        "attendance": 1,
    }
    assert db.query(Employee).count() == 2
    assert db.query(Attendance).count() == 0
    assert db.query(WorkLog).count() == 0
    assert db.query(Task).count() == 0
    assert db.query(TaskStatusEvent).count() == 0
    assert db.query(ChatMessage).count() == 0


def test_legacy_employee_schema_gets_stable_user_ids_and_active_flag(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    with engine.begin() as connection:
        connection.exec_driver_sql(
            "CREATE TABLE employees ("
            "id INTEGER PRIMARY KEY, name VARCHAR(100) NOT NULL, "
            "email VARCHAR(255) NOT NULL, password_hash VARCHAR(500) NOT NULL, "
            "role VARCHAR(30) NOT NULL)"
        )
        connection.exec_driver_sql(
            "INSERT INTO employees (id, name, email, password_hash, role) "
            "VALUES (7, 'Existing Staff', 'existing@example.test', 'hash', 'staff')"
        )

    monkeypatch.setattr(app_main, "engine", engine)
    app_main.ensure_employee_account_schema()
    with engine.connect() as connection:
        employee = connection.exec_driver_sql(
            "SELECT user_id, is_active FROM employees WHERE id = 7"
        ).one()
        indexes = {index["name"] for index in inspect(connection).get_indexes("employees")}
    assert employee.user_id == "SA-000007"
    assert bool(employee.is_active)
    assert "ix_employees_user_id" in indexes
    engine.dispose()


def test_fresh_database_bootstraps_admin_from_environment(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    monkeypatch.setattr(app_main, "engine", engine)
    monkeypatch.setattr(app_main, "SessionLocal", testing_session)
    monkeypatch.setenv("SMART_ASSOCIATE_BOOTSTRAP_ADMIN_ID", "first-admin")
    monkeypatch.setenv("SMART_ASSOCIATE_BOOTSTRAP_ADMIN_PASSWORD", "strong-bootstrap-password")
    monkeypatch.setenv("SMART_ASSOCIATE_ENABLE_DEMO_ACCOUNTS", "true")

    async def start_application():
        async with app_main.lifespan(app_main.app):
            with testing_session() as db:
                result = login(
                    LoginRequest(user_id="FIRST-ADMIN", password="strong-bootstrap-password"),
                    db,
                )
                assert result["user"]["role"] == "admin"
                assert db.query(Employee).count() == 1
                assert db.query(Attendance).count() == 0
                assert db.query(Task).count() == 0

    asyncio.run(start_application())
    engine.dispose()
