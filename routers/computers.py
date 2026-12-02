from fastapi import APIRouter, HTTPException
from sqlmodel import select
from database import SessionDep
from models import Computer, ComputerCreate, ComputerStatusUpdate

router = APIRouter(prefix="/computers", tags=["Lab Computers"])


@router.post("/", response_model=Computer)
def register_computer(pc: ComputerCreate, session: SessionDep):
    db_pc = Computer.model_validate(pc)
    session.add(db_pc)
    session.commit()
    session.refresh(db_pc)
    return db_pc


@router.get("/", response_model=list[Computer])
def list_computers(session: SessionDep):
    return session.exec(select(Computer)).all()


@router.patch("/{pc_id}", response_model=Computer)
def update_computer_status(
    pc_id: int, update: ComputerStatusUpdate, session: SessionDep
):
    db_pc = session.get(Computer, pc_id)
    if not db_pc:
        raise HTTPException(status_code=404, detail="Computer not found")

    data = update.model_dump(exclude_unset=True)
    db_pc.sqlmodel_update(data)

    session.add(db_pc)
    session.commit()
    session.refresh(db_pc)
    return db_pc


@router.delete("/{pc_id}")
def remove_computer(pc_id: int, session: SessionDep):
    pc = session.get(Computer, pc_id)
    if not pc:
        raise HTTPException(status_code=404, detail="Computer not found")

    session.delete(pc)
    session.commit()
    return {"ok": True}
