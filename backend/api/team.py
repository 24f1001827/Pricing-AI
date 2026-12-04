from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.auth import _user_payload, password_context
from core.database import get_db
from core.database_models import User
from core.dependencies import get_workspace_id, require_roles
from models.schemas import StaffPasswordResetRequest, TeamCreateEmployeeRequest

router = APIRouter()


@router.get("/employees")
def list_employees(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("owner", "admin")),
):
    ws_id = get_workspace_id(current_user)
    rows = (
        db.query(User)
        .filter(User.workspace_owner_id == ws_id, User.role == "employee")
        .order_by(User.created_at.desc())
        .all()
    )
    return {"employees": [_user_payload(u) for u in rows]}


@router.post("/employees", status_code=status.HTTP_201_CREATED)
def add_employee(
    payload: TeamCreateEmployeeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("owner", "admin")),
):
    ws_id = get_workspace_id(current_user)
    email = str(payload.email).lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="An account already exists for this email address.")
    employee = User(
        email=email,
        name=payload.name.strip(),
        hashed_password=password_context.hash(payload.password),
        auth_provider="local",
        is_admin=False,
        role="employee",
        workspace_owner_id=ws_id,
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return _user_payload(employee)


@router.delete("/employees/{employee_id}")
def remove_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("owner", "admin")),
):
    ws_id = get_workspace_id(current_user)
    emp = (
        db.query(User)
        .filter(
            User.id == employee_id,
            User.workspace_owner_id == ws_id,
            User.role == "employee",
        )
        .first()
    )
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found in your workspace")
    db.delete(emp)
    db.commit()
    return {"deleted": True, "id": employee_id}


@router.put("/employees/{employee_id}/password")
def reset_employee_password(
    employee_id: int,
    payload: StaffPasswordResetRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("owner", "admin")),
):
    ws_id = get_workspace_id(current_user)
    emp = (
        db.query(User)
        .filter(
            User.id == employee_id,
            User.workspace_owner_id == ws_id,
            User.role == "employee",
        )
        .first()
    )
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found in your workspace")
    emp.hashed_password = password_context.hash(payload.new_password)
    db.commit()
    return {"updated": True, "id": employee_id, "email": emp.email}

