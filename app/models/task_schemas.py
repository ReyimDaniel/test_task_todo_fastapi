from pydantic import BaseModel, ConfigDict
from .task_model import TaskStatus


class TaskBase(BaseModel):
    title: str
    description: str | None = None
    status: TaskStatus = TaskStatus.created


class TaskCreate(TaskBase):
    pass


class TaskUpdate(TaskBase):
    pass


class TaskUpdatePartial(BaseModel):
    title: str | None = None
    description: str | None = None
    status: TaskStatus | None = None


class TaskResponse(TaskBase):
    id: int
    uuid: str
    model_config = ConfigDict(from_attributes=True)
