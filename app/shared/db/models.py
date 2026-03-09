"""Import all model metadata for Alembic autogenerate."""

from app.modules.roles_permissions.models import Permission, Role, RolePermission
from app.modules.auth.models import RevokedRefreshToken
from app.modules.students.models import Student
from app.modules.users.models import User, UserRole

__all__ = [
    "User",
    "UserRole",
    "Role",
    "Permission",
    "RolePermission",
    "Student",
    "RevokedRefreshToken",
]
