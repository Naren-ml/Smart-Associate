from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "20261205_01"
down_revision = "20261107_01"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    tables = set(inspect(bind).get_table_names())
    if "chat_groups" not in tables:
        op.create_table(
            "chat_groups",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("name", sa.String(100), nullable=False),
            sa.Column(
                "created_by",
                sa.Integer(),
                sa.ForeignKey("employees.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("created_at", sa.DateTime(), nullable=False),
        )
        op.create_index("ix_chat_groups_id", "chat_groups", ["id"])
        op.create_index("ix_chat_groups_created_by", "chat_groups", ["created_by"])

    if "chat_group_members" not in tables:
        op.create_table(
            "chat_group_members",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "group_id",
                sa.Integer(),
                sa.ForeignKey("chat_groups.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "employee_id",
                sa.Integer(),
                sa.ForeignKey("employees.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.UniqueConstraint("group_id", "employee_id", name="uq_chat_group_member"),
        )
        op.create_index("ix_chat_group_members_group_id", "chat_group_members", ["group_id"])
        op.create_index("ix_chat_group_members_employee_id", "chat_group_members", ["employee_id"])
        op.create_index(
            "ix_chat_group_members_employee",
            "chat_group_members",
            ["employee_id", "group_id"],
        )

    if "group_chat_messages" not in tables:
        op.create_table(
            "group_chat_messages",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "group_id",
                sa.Integer(),
                sa.ForeignKey("chat_groups.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "sender_id",
                sa.Integer(),
                sa.ForeignKey("employees.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("body", sa.String(2000), nullable=False),
            sa.Column("is_announcement", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("created_at", sa.DateTime(), nullable=False),
        )
        op.create_index("ix_group_chat_messages_id", "group_chat_messages", ["id"])
        op.create_index("ix_group_chat_messages_group_id", "group_chat_messages", ["group_id"])
        op.create_index("ix_group_chat_messages_sender_id", "group_chat_messages", ["sender_id"])
        op.create_index("ix_group_chat_messages_created_at", "group_chat_messages", ["created_at"])
        op.create_index(
            "ix_group_chat_messages_group_created",
            "group_chat_messages",
            ["group_id", "created_at"],
        )


def downgrade():
    op.drop_table("group_chat_messages")
    op.drop_table("chat_group_members")
    op.drop_table("chat_groups")
