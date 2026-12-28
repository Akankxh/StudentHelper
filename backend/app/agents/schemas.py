from pydantic import BaseModel, Field
from app.schemas import Stream

class Path(BaseModel):
    exams: list[str] = Field(description="Short exam names found in exam_sources for this stream; empty if none")
    ai_automates: str = Field(description="One sentence: tasks AI is likely to automate in this field")
    growing_roles: str = Field(description="One sentence: roles that need human judgement")
    summer_plan: list[str] = Field(description="Exactly 3 safe, free or low-cost actions")

class Draft(BaseModel):
    stream: Stream
    summary: str = Field(description="Under 70 words, addressed to the student")
    next_steps: list[str] = Field(description="Exactly 3 short actions")
    pcm: Path
    pcb: Path
    talking_points: list[str] = Field(description="Exactly 3 respectful things to discuss with parents")

class Review(BaseModel):
    approved: bool
    issues: list[str] = Field(description="Empty when approved")
