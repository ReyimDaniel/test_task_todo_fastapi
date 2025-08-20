from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates
from app.core.db_helper import init_db
from app.controllers.task_controller import router as task_router

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

app = FastAPI(title="Async Task CRUD")
app.include_router(router=task_router, prefix="/task")


@app.on_event("startup")
async def on_startup():
    await init_db()


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)


@app.get("/")
async def homepage(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "title": "landing page"}
    )


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)
