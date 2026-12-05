from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "20261205_02"
down_revision = "20261205_01"
branch_labels = None
depends_on = None


def upgrade():
    if "chat_read_states" in inspect(op.get_bind()).get_table_names():
        return
    op.create_table(
        "chat_read_states",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "employee_id",
            sa.Integer(),
            sa.ForeignKey("employees.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("conversation_type", sa.String(10), nullable=False),
        sa.Column("conversation_id", sa.Integer(), nullable=False),
        sa.Column("last_read_message_id", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("last_read_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint(
            "employee_id",
            "conversation_type",
            "conversation_id",
            name="uq_chat_read_state_conversation",
        ),
    )
    op.create_index(
        "ix_chat_read_states_employee_id",
        "chat_read_states",
        ["employee_id"],
    )


def downgrade():
    if "chat_read_states" in inspect(op.get_bind()).get_table_names():
        op.drop_table("chat_read_states")
