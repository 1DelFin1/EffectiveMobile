"""add rbac and seed data

Revision ID: 7b1a9d8c4e5f
Revises: e2ca19fc4990
Create Date: 2026-03-18 22:45:00.000000

"""

from datetime import date, datetime, timezone
from typing import Sequence, Union
from uuid import UUID

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "7b1a9d8c4e5f"
down_revision: Union[str, Sequence[str], None] = "e2ca19fc4990"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    now = datetime.now(timezone.utc)

    op.alter_column(
        "users",
        "birthday",
        existing_type=sa.DateTime(),
        type_=sa.Date(),
        nullable=True,
        postgresql_using="birthday::date",
    )
    op.alter_column("users", "is_active", server_default=sa.true())
    op.alter_column("users", "is_superuser", server_default=sa.false())

    op.create_table(
        "roles",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_roles_name"), "roles", ["name"], unique=True)

    op.create_table(
        "permissions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("resource", sa.String(length=100), nullable=False),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("resource", "action", name="uq_permissions_resource_action"),
    )

    op.create_table(
        "role_permissions",
        sa.Column("role_id", sa.Uuid(), nullable=False),
        sa.Column("permission_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(["role_id"], ["roles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["permission_id"], ["permissions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("role_id", "permission_id"),
    )

    op.create_table(
        "user_roles",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("role_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["role_id"], ["roles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "role_id"),
    )

    admin_role_id = UUID("00000000-0000-0000-0000-000000000001")
    user_role_id = UUID("00000000-0000-0000-0000-000000000002")

    permission_ids = {
        ("users", "read_self"): UUID("00000000-0000-0000-0000-000000000101"),
        ("users", "update_self"): UUID("00000000-0000-0000-0000-000000000102"),
        ("users", "delete_self"): UUID("00000000-0000-0000-0000-000000000103"),
        ("users", "read_any"): UUID("00000000-0000-0000-0000-000000000104"),
        ("users", "update_any"): UUID("00000000-0000-0000-0000-000000000105"),
        ("users", "delete_any"): UUID("00000000-0000-0000-0000-000000000106"),
        ("documents", "read"): UUID("00000000-0000-0000-0000-000000000107"),
        ("documents", "create"): UUID("00000000-0000-0000-0000-000000000108"),
        ("reports", "read"): UUID("00000000-0000-0000-0000-000000000109"),
        ("access_rules", "manage"): UUID("00000000-0000-0000-0000-000000000110"),
    }

    admin_user_id = UUID("00000000-0000-0000-0000-000000000201")
    regular_user_id = UUID("00000000-0000-0000-0000-000000000202")

    roles_table = sa.table(
        "roles",
        sa.column("id", sa.Uuid()),
        sa.column("name", sa.String),
        sa.column("description", sa.String),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )
    op.bulk_insert(
        roles_table,
        [
            {
                "id": admin_role_id,
                "name": "admin",
                "description": "System administrator",
                "created_at": now,
                "updated_at": now,
            },
            {
                "id": user_role_id,
                "name": "user",
                "description": "Default user role",
                "created_at": now,
                "updated_at": now,
            },
        ],
    )

    permissions_table = sa.table(
        "permissions",
        sa.column("id", sa.Uuid()),
        sa.column("resource", sa.String),
        sa.column("action", sa.String),
        sa.column("description", sa.String),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )
    op.bulk_insert(
        permissions_table,
        [
            {
                "id": permission_id,
                "resource": resource,
                "action": action,
                "description": f"{resource}:{action}",
                "created_at": now,
                "updated_at": now,
            }
            for (resource, action), permission_id in permission_ids.items()
        ],
    )

    users_table = sa.table(
        "users",
        sa.column("id", sa.Uuid()),
        sa.column("email", sa.String),
        sa.column("name", sa.String),
        sa.column("surname", sa.String),
        sa.column("patronymic", sa.String),
        sa.column("birthday", sa.Date()),
        sa.column("hashed_password", sa.String),
        sa.column("is_active", sa.Boolean),
        sa.column("is_superuser", sa.Boolean),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )
    op.bulk_insert(
        users_table,
        [
            {
                "id": admin_user_id,
                "email": "admin@example.com",
                "name": "Admin",
                "surname": "System",
                "patronymic": "Root",
                "birthday": date(1990, 1, 1),
                "hashed_password": "$pbkdf2-sha256$29000$2HsvBYBwLgXAGENIKaV0bg$u2HHBkZ3GQIVECG8eiVN6BR3UKIibomIEz4pu33SJXA",
                "is_active": True,
                "is_superuser": True,
                "created_at": now,
                "updated_at": now,
            },
            {
                "id": regular_user_id,
                "email": "user@example.com",
                "name": "Regular",
                "surname": "User",
                "patronymic": "Default",
                "birthday": date(1997, 5, 14),
                "hashed_password": "$pbkdf2-sha256$29000$uff.f6/1HqO0VgrBmJNyrg$sj.sBKJwVYZdtRc/jFwWLtJ1GMkSTIs76TjouV3z.nw",
                "is_active": True,
                "is_superuser": False,
                "created_at": now,
                "updated_at": now,
            },
        ],
    )

    role_permissions_table = sa.table(
        "role_permissions",
        sa.column("role_id", sa.Uuid()),
        sa.column("permission_id", sa.Uuid()),
    )
    op.bulk_insert(
        role_permissions_table,
        [
            {"role_id": user_role_id, "permission_id": permission_ids[("users", "read_self")]},
            {"role_id": user_role_id, "permission_id": permission_ids[("users", "update_self")]},
            {"role_id": user_role_id, "permission_id": permission_ids[("users", "delete_self")]},
            {"role_id": user_role_id, "permission_id": permission_ids[("documents", "read")]},
            {"role_id": admin_role_id, "permission_id": permission_ids[("users", "read_self")]},
            {"role_id": admin_role_id, "permission_id": permission_ids[("users", "update_self")]},
            {"role_id": admin_role_id, "permission_id": permission_ids[("users", "delete_self")]},
            {"role_id": admin_role_id, "permission_id": permission_ids[("users", "read_any")]},
            {"role_id": admin_role_id, "permission_id": permission_ids[("users", "update_any")]},
            {"role_id": admin_role_id, "permission_id": permission_ids[("users", "delete_any")]},
            {"role_id": admin_role_id, "permission_id": permission_ids[("documents", "read")]},
            {"role_id": admin_role_id, "permission_id": permission_ids[("documents", "create")]},
            {"role_id": admin_role_id, "permission_id": permission_ids[("reports", "read")]},
            {"role_id": admin_role_id, "permission_id": permission_ids[("access_rules", "manage")]},
        ],
    )

    user_roles_table = sa.table(
        "user_roles",
        sa.column("user_id", sa.Uuid()),
        sa.column("role_id", sa.Uuid()),
    )
    op.bulk_insert(
        user_roles_table,
        [
            {"user_id": admin_user_id, "role_id": admin_role_id},
            {"user_id": regular_user_id, "role_id": user_role_id},
        ],
    )


def downgrade() -> None:
    op.execute(
        sa.text(
            "DELETE FROM users WHERE email IN ('admin@example.com', 'user@example.com')"
        )
    )

    op.drop_table("user_roles")
    op.drop_table("role_permissions")
    op.drop_table("permissions")
    op.drop_index(op.f("ix_roles_name"), table_name="roles")
    op.drop_table("roles")

    op.alter_column("users", "is_superuser", server_default=None)
    op.alter_column("users", "is_active", server_default=None)
    op.execute(sa.text("UPDATE users SET birthday = CURRENT_DATE WHERE birthday IS NULL"))
    op.alter_column(
        "users",
        "birthday",
        existing_type=sa.Date(),
        type_=sa.DateTime(),
        nullable=False,
        postgresql_using="birthday::timestamp",
    )
