from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.rbac import require_permission
from app.modules.students.repository import StudentRepository
from app.modules.students.schemas import StudentCreate, StudentListResponse, StudentOut, StudentUpdate
from app.modules.students.service import StudentService

router = APIRouter()


@router.post("", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
async def create_student(
    payload: StudentCreate,
    db: AsyncSession = Depends(get_db),
    _: object = Depends(require_permission("student.create")),
) -> StudentOut:
    service = StudentService(StudentRepository(db))
    student = await service.create_student(payload)
    await db.commit()
    return StudentOut.model_validate(student)


@router.get("/{student_id}", response_model=StudentOut)
async def get_student(
    student_id: str,
    db: AsyncSession = Depends(get_db),
    _: object = Depends(require_permission("student.read")),
) -> StudentOut:
    service = StudentService(StudentRepository(db))
    student = await service.get_student(student_id)
    return StudentOut.model_validate(student)


@router.get("", response_model=StudentListResponse)
async def list_students(
    school_id: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    class_id: str | None = Query(None),
    q: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    _: object = Depends(require_permission("student.read")),
) -> StudentListResponse:
    repo = StudentRepository(db)
    rows, total = await repo.list(school_id=school_id, page=page, page_size=page_size, class_id=class_id, q=q)
    return StudentListResponse(
        items=[StudentOut.model_validate(row) for row in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.patch("/{student_id}", response_model=StudentOut)
async def update_student(
    student_id: str,
    payload: StudentUpdate,
    db: AsyncSession = Depends(get_db),
    _: object = Depends(require_permission("student.update")),
) -> StudentOut:
    service = StudentService(StudentRepository(db))
    student = await service.update_student(student_id, payload)
    await db.commit()
    return StudentOut.model_validate(student)


@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_student(
    student_id: str,
    db: AsyncSession = Depends(get_db),
    _: object = Depends(require_permission("student.delete")),
) -> None:
    service = StudentService(StudentRepository(db))
    await service.delete_student(student_id)
    await db.commit()
