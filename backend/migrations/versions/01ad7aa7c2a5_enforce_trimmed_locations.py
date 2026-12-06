"""enforce trimmed locations

Revision ID: 01ad7aa7c2a5
Revises: b3da3d075c7c
Create Date: 2026-12-07 01:02:07.940526
"""

from typing import Sequence, Union

from alembic import op

revision: str = "01ad7aa7c2a5"
down_revision: Union[str, None] = "b3da3d075c7c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_locations_building_trimmed", "locations", "building = btrim(building)"
    )
    op.create_check_constraint("ck_locations_room_trimmed", "locations", "room = btrim(room)")


def downgrade() -> None:
    op.drop_constraint("ck_locations_room_trimmed", "locations", type_="check")
    op.drop_constraint("ck_locations_building_trimmed", "locations", type_="check")
