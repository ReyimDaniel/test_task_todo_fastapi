from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Task
from app.models import TaskCreate, TaskUpdate, TaskUpdatePartial


async def get_task_list(session: AsyncSession) -> list[Task]:
    result = await session.execute(select(Task).order_by(Task.id))
    return result.scalars().all()


async def get_task_by_id(session: AsyncSession, task_id: int) -> Task | None:
    result = await session.execute(select(Task).where(Task.id == task_id))
    return result.scalar_one_or_none()


async def get_task_by_uuid(session: AsyncSession, task_uuid: str) -> Task | None:
    result = await session.execute(select(Task).where(Task.uuid == task_uuid))
    return result.scalar_one_or_none()


async def create_task(session: AsyncSession, task_in: TaskCreate) -> Task:
    task = Task(**task_in.model_dump())
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task


async def update_task(session: AsyncSession, task_id: int, task_in: TaskUpdate | TaskUpdatePartial) -> Task | None:
    task = await get_task_by_id(session, task_id)
    if not task:
        return None
    for field, value in task_in.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    await session.commit()
    await session.refresh(task)
    return task


async def delete_task(session: AsyncSession, task_id: int) -> bool:
    task = await get_task_by_id(session, task_id)
    if not task:
        return False
    await session.delete(task)
    await session.commit()
    return True
