from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import schemas
import models
import auth
from database import get_db

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"]
)


# ================================
# CREATE TASK (Protected)
# ================================

@router.post("/", response_model=schemas.Task, status_code=status.HTTP_201_CREATED)
def create_task(
        task: schemas.TaskCreate,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_active_user)
):
    """
    ახალი Task-ის შექმნა (მხოლოდ ავტორიზებული User-ებისთვის)
    """
    new_task = models.Task(
        title=task.title,
        description=task.description,
        priority=task.priority,
        owner_id=current_user.id  # User-ის ID ავტომატურად
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


# ================================
# GET ALL TASKS (User-ის Task-ები)
# ================================

@router.get("/", response_model=List[schemas.Task])
def get_all_tasks(
        skip: int = 0,
        limit: int = 10,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_active_user)
):
    """
    მიმდინარე User-ის ყველა Task-ის მიღება
    """
    # მხოლოდ current_user-ის Task-ები
    tasks = db.query(models.Task).filter(
        models.Task.owner_id == current_user.id
    ).offset(skip).limit(limit).all()

    return tasks


# ================================
# GET ONE TASK (Protected)
# ================================

@router.get("/{task_id}", response_model=schemas.Task)
def get_task(
        task_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_active_user)
):
    """
    კონკრეტული Task-ის მიღება
    """
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == current_user.id  # მხოლოდ საკუთარი
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task ID {task_id} ვერ მოიძებნა ან არ გეკუთვნის"
        )

    return task


# ================================
# UPDATE TASK (Protected)
# ================================

@router.put("/{task_id}", response_model=schemas.Task)
def update_task(
        task_id: int,
        task_update: schemas.TaskUpdate,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_active_user)
):
    """
    Task-ის განახლება (მხოლოდ Owner-მა შეიძლება)
    """
    # მხოლოდ საკუთარი Task
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == current_user.id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task ID {task_id} ვერ მოიძებნა ან არ გეკუთვნის"
        )

    # განახლება
    update_data = task_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task


# ================================
# DELETE TASK (Protected)
# ================================

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
        task_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_active_user)
):
    """
    Task-ის წაშლა (მხოლოდ Owner-მა შეიძლება)
    """
    # მხოლოდ საკუთარი Task
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == current_user.id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task ID {task_id} ვერ მოიძებნა ან არ გეკუთვნის"
        )

    db.delete(task)
    db.commit()

    return None