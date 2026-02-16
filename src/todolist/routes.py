from fastapi import APIRouter, Depends, Request, HTTPException, Query
from sqlmodel import Session, select
from typing import List

from .deps import get_current_user
from .database import get_session
from .limiter import limiter  
from .models import Task
from .schemas import TaskCreate, TaskUpdate, TaskResponse

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"],
    dependencies=[Depends(get_current_user)]
)

@router.post(
    "/", 
    response_model=TaskResponse, 
    status_code=201
)
@limiter.limit("5/minute")
async def create_task(
    request: Request,
    task: TaskCreate,
    session: Session = Depends(get_session),
):
    db_task = Task(**task.model_dump())
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task

@router.get(
    "/", 
    response_model=List[TaskResponse]      
)
@limiter.limit("100/minute")
async def read_tasks(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, le=100),
    session: Session = Depends(get_session),
):
    statement = select(Task).offset(skip).limit(limit)
    return session.exec(statement).all()

@router.get(
    "/{task_id}", 
    response_model=TaskResponse
)
@limiter.limit("100/minute")
async def read_task(
    request: Request,
    task_id: int,
    session: Session = Depends(get_session),
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch(
    "/{task_id}", 
    response_model=TaskResponse
)
@limiter.limit("15/minute")
async def update_task(
    request: Request,
    task_id: int,
    updates: TaskUpdate,
    session: Session = Depends(get_session),
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    update_data = updates.model_dump(
        exclude_unset=True,
        exclude_none=True,  
    )

    for key, value in update_data.items():
        setattr(task, key, value)

    session.add(task)
    session.commit()
    session.refresh(task)
    return task

@router.delete(
    "/{task_id}", 
    status_code=204
)
@limiter.limit("5/minute")
async def delete_task(
    request: Request,
    task_id: int,
    session: Session = Depends(get_session),
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    session.delete(task)
    session.commit()
