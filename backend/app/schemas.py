from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Stream = Literal["PCM", "PCB"]

class AssessRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    school_name: str = Field(min_length=1, max_length=120)
    city: str = Field(default="Chennai", min_length=1, max_length=80)
    mode: Literal["decided", "undecided"]
    target_stream: Stream | None = None
    parent_preferred_stream: Stream | None = None
    parent_consent: Literal[True]
    clarity_before: int = Field(ge=1, le=5)
    utm_campaign: str | None = Field(default=None, max_length=80)
    answers: dict[str, int] = Field(max_length=40)

    request_id: UUID | None = None

    @field_validator("school_name", "city", "utm_campaign", mode="before")
    @classmethod
    def clean_text(cls, v):  # Postgres rejects NUL bytes; extra spaces would split one school into two
        return " ".join(v.replace("\x00", "").split()) if isinstance(v, str) else v

    @model_validator(mode="after")
    def decided_needs_target(self):
        if self.mode == "decided" and not self.target_stream:
            raise ValueError("target_stream is required when mode is 'decided'")
        return self

class Alignment(BaseModel):
    parent: Stream | None
    matches: bool | None
    talking_points: list[str]

class Resource(BaseModel):
    source: str
    title: str
    url: str
    published: str | None = None

class PathInsight(BaseModel):
    exams: list[str]
    ai_automates: str
    growing_roles: str
    summer_plan: list[str]

class Insight(BaseModel):
    stream: Stream
    summary: str
    next_steps: list[str]
    resources: list[Resource]
    paths: dict[Stream, PathInsight]
    talking_points: list[str]

class CareerTrack(BaseModel):
    stream: Stream
    track_name: str
    tagline: str
    interest_tags: list[str]
    target_degrees: list[str]
    entrance_exams: list[str]
    what_ai_automates: str
    human_edge_2032: str
    emerging_roles: list[str]
    weekend_micro_experiment: str
    fit: int
    why_this_fits_you: str

class Report(BaseModel):
    assessment_id: str
    scores: dict[Stream, int]
    top_stream: Stream
    runner_up_stream: Stream
    close: bool
    reasons: list[str]
    watch_outs: list[str]
    roadmaps: dict[Stream, dict]
    alignment: Alignment
    note: str
    career_tracks: list[CareerTrack]
    adjacent_tracks: list[CareerTrack]
    ai: Insight | None = None

class Question(BaseModel):
    id: str
    block: int
    text: str
    options: list[str]

class Feedback(BaseModel):
    clarity_after: int | None = Field(default=None, ge=1, le=5)
    pdf_downloaded: bool | None = None
    whatsapp_shared: bool | None = None

class PublicStats(BaseModel):
    total_assessed: int

class AdminStats(BaseModel):
    total: int
    app_opens: int
    schools: dict[str, int]
    stream_pct: dict[str, float]
    whatsapp_rate: float
    pdf_rate: float
    avg_clarity_lift: float | None
    clarity_responses: int
