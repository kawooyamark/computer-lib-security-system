from datetime import datetime
from sqlmodel import Field, SQLModel


# --- LAB COMPUTER MODELS ---
class ComputerBase(SQLModel):
    pc_name: str = Field(unique=True, index=True, min_length=2, max_length=30)
    lab_room: str = Field(default="Main Lab", max_length=50)
    status: str = Field(default="Available")  # Available, Active, Flagged, Maintenance


class Computer(ComputerBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    current_student: str | None = None


class ComputerCreate(ComputerBase):
    pass


class ComputerStatusUpdate(SQLModel):
    status: str | None = None
    current_student: str | None = None


# --- STUDENT ACTIVITY LOG MODELS ---
class ActivityLogCreate(SQLModel):
    computer_id: int = Field(foreign_key="computer.id")
    student_name: str = Field(min_length=2, max_length=50)
    student_class: str = Field(min_length=1, max_length=20)
    app_or_url: str = Field(min_length=2, max_length=120)
    duration_minutes: int = Field(default=5, gt=0)


class ActivityLog(ActivityLogCreate, table=True):
    id: int | None = Field(default=None, primary_key=True)
    is_misuse: bool = Field(default=False)
    alert_reason: str | None = None
    timestamp: str = Field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


# --- PROHIBITED KEYWORD RULES ---
class BlockedRule(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    keyword: str = Field(unique=True, min_length=2, max_length=50)
    category: str = Field(default="Misuse")  # Gaming, Social Media, Proxy, Streaming
