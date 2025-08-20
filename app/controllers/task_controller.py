from http.client import HTTPException

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import TaskResponse, task_schemas
from app.core.db_helper import get_session
from app.repositories import task_repository

router = APIRouter(tags=['tasks'])


@router.get("/tasks/{task_id}", response_model=TaskResponse,
            description="Получить запись о задаче по её ID идентификатору.")
async def get_task(task_id: int, session: AsyncSession = Depends(get_session)):
    task = await task_repository.get_task_by_id(session, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.get("/tasks", response_model=list[TaskResponse],
            description="Получить список всех задач.")
async def get_tasks_list(session: AsyncSession = Depends(get_session)):
    return await task_repository.get_task_list(session=session)


@router.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED,
             description="Добавить новую задачу.")
async def create_task(task_in: task_schemas.TaskCreate, session: AsyncSession = Depends(get_session)):
    return await task_repository.create_task(session=session, task_in=task_in)


@router.put("/tasks/{task_id}", response_model=TaskResponse,
            description="Обновить конкретную задачу по ID идентификатору.")
async def update_task(task_id: int, task_in: task_schemas.TaskUpdate, session: AsyncSession = Depends(get_session)):
    task = await task_repository.update_task(session, task_id=task_id, task_in=task_in)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/tasks/{task_id}", response_model=TaskResponse,
              description="Обновить конкретную задачу по ID идентификатору.")
async def partial_update_task(task_id: int, task_in: task_schemas.TaskUpdatePartial,
                              session: AsyncSession = Depends(get_session)):
    task = await task_repository.update_task(session, task_id=task_id, task_in=task_in)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.delete("/tasks/{task_id}",
               description="Удалить конкретную задачу по ID идентификатору.")
async def delete_task(task_id: int, session: AsyncSession = Depends(get_session)):
    ok = await task_repository.delete_task(session, task_id=task_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"ok": True}


@router.get("/tasks/uuid/{task_uuid}", response_model=TaskResponse,
            description="Обновить конкретную задачу по UUID идентификатору.")
async def read_task_by_uuid(task_uuid: str, session: AsyncSession = Depends(get_session)):
    task = await task_repository.get_task_by_uuid(session, task_uuid)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
