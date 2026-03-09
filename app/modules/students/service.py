from fastapi import HTTPException, status

from app.modules.students.models import Student
from app.modules.students.repository import StudentRepository
from app.modules.students.schemas import StudentCreate, StudentUpdate


class StudentService:
    def __init__(self, repo: StudentRepository) -> None:
        self.repo = repo

    async def create_student(self, payload: StudentCreate) -> Student:
        student = Student(**payload.model_dump())
        return await self.repo.create(student)

    async def get_student(self, student_id: str) -> Student:
        student = await self.repo.get_by_id(student_id)
        if not student:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
        return student

    async def update_student(self, student_id: str, payload: StudentUpdate) -> Student:
        student = await self.get_student(student_id)
        return await self.repo.update(student, payload)

    async def delete_student(self, student_id: str) -> None:
        student = await self.get_student(student_id)
        await self.repo.soft_delete(student)
