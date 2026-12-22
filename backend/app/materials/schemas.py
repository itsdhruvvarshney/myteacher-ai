"""Owner-facing data only. Never expose checksums, storage paths or frame offsets."""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.materials.compiler import CLO


class Summary(BaseModel):
    model_config = ConfigDict(extra="forbid")
    material_id: UUID
    display_name: str
    format: Literal["PDF", "PPT", "PPTX", "TXT"]
    uploaded_at: str
    status: Literal["queued", "processing", "ready", "needs_attention", "failed"]
    review_reason: Literal["visuals", "partial", "preview", "no_text"] | None
    page_count: int | None
    size_bytes: int
    source_revision_id: UUID
    extraction_revision_id: UUID | None
    operation_id: UUID
    message: str | None
    can_recompile: bool
    can_retry: bool
    can_generate_preview: bool


class Library(BaseModel):
    items: list[Summary]
    more: bool
    max_bytes: int


class Command(BaseModel):
    operation_id: UUID
    operation_state: str
    created_at: str
    result_ref: str
    material: Summary


class TopicSummary(BaseModel):
    topic_id: UUID
    title: str
    position: int = Field(gt=0)
    quality: Literal["text", "partial"]
    description: str
    title_origin: Literal["heading", "inferred"]
    content_revision: int


class Outline(BaseModel):
    extraction_revision_id: UUID | None
    items: list[TopicSummary]


class Structure(Summary):
    metadata: dict[str, str]
    sections: list[dict]
    quality: list[str]
    missing_previews: list[int]
    topics: list[TopicSummary] = Field(default_factory=list)
    excluded_positions: list[int] = Field(default_factory=list)


class Block(BaseModel):
    model_config = ConfigDict(extra="allow")
    reference_id: UUID
    position: int = Field(gt=0)
    order: int = Field(gt=0)
    kind: str
    text: str
    locator_kind: Literal["page", "slide", "paragraph"]


class Source(BaseModel):
    material_id: UUID
    source_revision_id: UUID
    extraction_revision_id: UUID
    position: int = Field(gt=0)
    quality: str
    preview: str
    media: list[dict]
    blocks: list[Block]


class LearningView(CLO):
    current: bool


class Retired(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: UUID
    attempted_on: str
    kind: str
    score: int | None
    scorable: int
    skipped: int
    uncertain: int
    invalidated: int


class History(BaseModel):
    more: bool
    items: list[Retired]
