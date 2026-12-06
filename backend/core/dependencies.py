from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from core.database import get_db
from core.database_models import User
from core.config import SECRET_KEY
from jose import jwt

security = HTTPBearer(auto_error=False)


def get_user_role(user: User) -> str:
    if getattr(user, "role", None):
        return user.role
    return "admin" if user.is_admin else "owner"


def get_workspace_id(user: User) -> int:
    """Return the workspace owner's user_id (employees share their owner's workspace)."""
    if get_user_role(user) == "employee" and user.workspace_owner_id:
        return int(user.workspace_owner_id)
    return int(user.id)


def is_employee(user: User) -> bool:
    return get_user_role(user) == "employee"


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    try:
        token = credentials.credentials if credentials else request.cookies.get("auth_token")
        if not token:
            raise HTTPException(status_code=401, detail="Authentication required")
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        if payload.get("purpose") not in (None, "session"):
            raise HTTPException(status_code=401, detail="Invalid session token")
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    if not getattr(user, "is_active", True):
        raise HTTPException(status_code=403, detail="Account is suspended")
    if get_user_role(user) == "employee" and user.workspace_owner_id:
        owner = db.query(User).filter(User.id == int(user.workspace_owner_id)).first()
        if owner and not getattr(owner, "is_active", True):
            raise HTTPException(status_code=403, detail="Workspace is suspended")

    return user


def require_roles(*allowed_roles: str):
    """Dependency enforcing that the authenticated user holds one of allowed_roles."""
    def _checker(current_user: User = Depends(get_current_user)) -> User:
        role = get_user_role(current_user)
        if role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied: requires role {', '.join(allowed_roles)}",
            )
        return current_user

    return _checker
