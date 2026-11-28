"""Initial migration — create all LeafDoc tables

Revision ID: 001_initial
Revises:
Create Date: 2025-01-01 00:00:00
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision    = "001_initial"
down_revision = None
branch_labels = None
depends_on    = None


def upgrade() -> None:
    # ── users ────────────────────────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column("id",            sa.Integer(),     nullable=False),
        sa.Column("username",      sa.String(50),    nullable=False),
        sa.Column("email",         sa.String(100),   nullable=False),
        sa.Column("password_hash", sa.String(255),   nullable=False),
        sa.Column("full_name",     sa.String(100),   nullable=True),
        sa.Column("phone",         sa.String(15),    nullable=True),
        sa.Column("location",      sa.String(100),   nullable=True),
        sa.Column("role",
            sa.Enum("user", "admin", name="userrole"),
            nullable=False, server_default="user"),
        sa.Column("is_active",   sa.Boolean(),       nullable=True, server_default="true"),
        sa.Column("is_verified", sa.Boolean(),       nullable=True, server_default="false"),
        sa.Column("created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"), nullable=True),
        sa.Column("updated_at",  sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_login",  sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_id",       "users", ["id"],       unique=False)
    op.create_index("ix_users_username", "users", ["username"], unique=True)
    op.create_index("ix_users_email",    "users", ["email"],    unique=True)

    # ── crops ─────────────────────────────────────────────────────────────────
    op.create_table(
        "crops",
        sa.Column("id",              sa.Integer(),   nullable=False),
        sa.Column("name",            sa.String(80),  nullable=False),
        sa.Column("scientific_name", sa.String(120), nullable=True),
        sa.Column("family",          sa.String(80),  nullable=True),
        sa.Column("season",          sa.String(50),  nullable=True),
        sa.Column("origin_region",   sa.String(80),  nullable=True),
        sa.Column("description",     sa.Text(),      nullable=True),
        sa.Column("created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    # ── diseases ──────────────────────────────────────────────────────────────
    op.create_table(
        "diseases",
        sa.Column("id",             sa.Integer(),    nullable=False),
        sa.Column("crop_id",        sa.Integer(),    nullable=False),
        sa.Column("name",           sa.String(150),  nullable=False),
        sa.Column("class_label",    sa.String(100),  nullable=False),
        sa.Column("description",    sa.Text(),       nullable=True),
        sa.Column("cause",          sa.Text(),       nullable=True),
        sa.Column("symptoms",       sa.Text(),       nullable=True),
        sa.Column("treatment",      sa.Text(),       nullable=True),
        sa.Column("pesticide",      sa.String(200),  nullable=True),
        sa.Column("prevention",     sa.Text(),       nullable=True),
        sa.Column("severity_level",
            sa.Enum("Low", "Medium", "High", name="severitylevel"),
            nullable=True, server_default="Medium"),
        sa.Column("image_sample",   sa.String(255),  nullable=True),
        sa.Column("is_healthy",     sa.Boolean(),    nullable=True, server_default="false"),
        sa.Column("created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"), nullable=True),
        sa.Column("updated_at",
            sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["crop_id"], ["crops.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_diseases_class_label", "diseases", ["class_label"], unique=True)

    # ── predictions ───────────────────────────────────────────────────────────
    op.create_table(
        "predictions",
        sa.Column("id",               sa.Integer(),      nullable=False),
        sa.Column("user_id",          sa.Integer(),      nullable=False),
        sa.Column("disease_id",       sa.Integer(),      nullable=True),
        sa.Column("image_path",       sa.String(255),    nullable=False),
        sa.Column("image_filename",   sa.String(100),    nullable=False),
        sa.Column("confidence_score", sa.Float(),        nullable=False),
        sa.Column("top_predictions",  sa.Text(),         nullable=True),
        sa.Column("model_version",    sa.String(20),     nullable=True),
        sa.Column("processing_time",  sa.Float(),        nullable=True),
        sa.Column("feedback",
            sa.Enum("Correct", "Incorrect", "Unsure", name="feedbacktype"),
            nullable=True),
        sa.Column("notes",        sa.Text(),             nullable=True),
        sa.Column("predicted_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"), nullable=True),
        sa.ForeignKeyConstraint(["user_id"],    ["users.id"],    ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["disease_id"], ["diseases.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("predictions")
    op.drop_table("diseases")
    op.drop_table("crops")
    op.drop_table("users")
    op.execute("DROP TYPE IF EXISTS userrole")
    op.execute("DROP TYPE IF EXISTS severitylevel")
    op.execute("DROP TYPE IF EXISTS feedbacktype")
