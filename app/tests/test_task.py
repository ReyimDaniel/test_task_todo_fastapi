import pytest
import pytest_asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.models import TaskCreate, TaskUpdate
from app.models import Base
from app.models import TaskStatus, Task
from app.repositories import task_repository

DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


@pytest_asyncio.fixture(scope="function", autouse=True)
async def async_session():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_create_task(async_session):
    task_in = TaskCreate(
        title="Test Task",
        description="Description",
        status=TaskStatus.created,
    )

    task = await task_repository.create_task(session=async_session, task_in=task_in)

    assert task.id is not None
    assert task.title == "Test Task"
    assert task.status == TaskStatus.created


@pytest.mark.asyncio
async def test_get_task(async_session):
    # Создаем задачу
    task_in = TaskCreate(title="Get Task", description="To get", status=TaskStatus.created)
    task = await task_repository.create_task(session=async_session, task_in=task_in)

    # Получаем через репозиторий
    found = await task_repository.get_task_by_id(session=async_session, task_id=task.id)

    assert found is not None
    assert found.id == task.id
    assert found.title == "Get Task"


@pytest.mark.asyncio
async def test_get_task_by_uuid(async_session):
    # Создаем задачу
    task_in = TaskCreate(
        title="UUID Task",
        description="Test UUID",
        status=TaskStatus.created,
    )
    task = await task_repository.create_task(session=async_session, task_in=task_in)

    # Получаем задачу по UUID
    found = await task_repository.get_task_by_uuid(session=async_session, task_uuid=task.uuid)

    assert found is not None
    assert found.id == task.id
    assert found.uuid == task.uuid
    assert found.title == "UUID Task"


@pytest.mark.asyncio
async def test_update_task(async_session):
    # Создаем задачу
    task_in = TaskCreate(title="Old Title", description="Old", status=TaskStatus.created)
    task = await task_repository.create_task(session=async_session, task_in=task_in)

    # Обновляем
    update_in = TaskUpdate(title="New Title", description="New", status=TaskStatus.in_progress)
    updated = await task_repository.update_task(session=async_session, task_id=task.id, task_in=update_in)

    assert updated.title == "New Title"
    assert updated.status == TaskStatus.in_progress


@pytest.mark.asyncio
async def test_delete_task(async_session):
    # Создаем задачу
    task_in = TaskCreate(title="Delete Me", description="Remove", status=TaskStatus.created)
    task = await task_repository.create_task(session=async_session, task_in=task_in)

    # Удаляем
    result = await task_repository.delete_task(session=async_session, task_id=task.id)
    assert result is True

    # Проверяем что задачи нет
    stmt = select(Task).where(Task.id == task.id)
    res = await async_session.execute(stmt)
    deleted_task = res.scalar_one_or_none()
    assert deleted_task is None
