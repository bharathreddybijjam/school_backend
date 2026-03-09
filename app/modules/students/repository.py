from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.students.models import Student
from app.modules.students.schemas import StudentUpdate


class StudentRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, student: Student) -> Student:
        self.db.add(student)
        await self.db.flush()
        await self.db.refresh(student)
        return student

    async def get_by_id(self, student_id: str) -> Student | None:
        result = await self.db.execute(
            select(Student).where(Student.id == student_id, Student.is_deleted.is_(False))
        )
        return result.scalar_one_or_none()

    async def list(
        self,
        school_id: str,
        page: int,
        page_size: int,
        class_id: str | None = None,
        q: str | None = None,
    ) -> tuple[list[Student], int]:
        filters = [Student.school_id == school_id, Student.is_deleted.is_(False)]
        if class_id:
            filters.append(Student.class_id == class_id)
        if q:
            filters.append(Student.full_name.ilike(f"%{q}%"))

        stmt = select(Student).where(*filters).offset((page - 1) * page_size).limit(page_size)
        count_stmt = select(func.count(Student.id)).where(*filters)

        rows = await self.db.execute(stmt)
        total = await self.db.scalar(count_stmt)
        return list(rows.scalars().all()), int(total or 0)

    async def update(self, student: Student, payload: StudentUpdate) -> Student:
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(student, key, value)
        await self.db.flush()
        await self.db.refresh(student)
        return student

    async def soft_delete(self, student: Student) -> None:
        student.is_deleted = True
        await self.db.flush()
