"""Deterministic, source-only topic candidates. No prompt or document execution."""

import re
from datetime import datetime
from typing import Literal
from uuid import UUID, uuid5

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Evidence(Record):
    reference_id: UUID
    locator_kind: Literal["page", "slide", "paragraph"]
    position: int = Field(gt=0)
    order: int = Field(gt=0)
    text: str = Field(min_length=1)
    origin: Literal["source"] = "source"


class Candidate(Record):
    name: str = Field(min_length=1)
    reference_id: UUID
    confidence: float = Field(ge=0, le=1)
    origin: Literal["explicit", "inferred", "weak"]
    review: Literal["pending", "accepted", "rejected"] = "pending"


class Concept(Candidate):
    concept_id: UUID
    definition: str | None


class Objective(Record):
    objective_id: UUID
    concept_id: UUID
    reference_id: UUID
    action: str
    origin: Literal["derived"] = "derived"


class Item(Record):
    objective_id: UUID
    concept_id: UUID
    reference_id: UUID
    purpose: Literal["diagnostic", "practice", "reassessment"]
    question_type: Literal["short_answer"] = "short_answer"
    prompt: str
    answer_key: str
    rubric: str = "1 point for the source relationship in equivalent words, 0 if missing or contradicted."
    difficulty: Literal["recall"] = "recall"
    review: Literal["pending", "accepted", "rejected"] = "pending"


class CLO(Record):
    schema_version: Literal[1]
    material_id: UUID
    source_revision_id: UUID
    extraction_revision_id: UUID
    topic_id: UUID
    clo_id: UUID
    content_revision: int = Field(gt=0)
    created_at: datetime
    updated_at: datetime
    title: str
    title_origin: Literal["heading", "inferred"]
    parent: UUID | None
    subject: str | None = None
    section_reference: UUID | None = None
    prerequisite_state: Literal["unknown", "candidates"] = "unknown"
    quality: Literal["text", "partial"]
    confidence: float = Field(ge=0, le=1)
    review: Literal["pending", "accepted", "rejected"] = "pending"
    evidence: list[Evidence]
    concepts: list[Concept] = Field(min_length=1)
    definitions: list[UUID]
    glossary: list[UUID]
    explanations: list[UUID]
    examples: list[UUID]
    prerequisites: list[Candidate]
    objectives: list[Objective] = Field(min_length=1)
    assessment_blueprint: list[Item]

    @model_validator(mode="after")
    def coverage(self):
        refs = {e.reference_id: e.text for e in self.evidence}
        concepts = {c.concept_id: c.reference_id for c in self.concepts}
        if any(r not in refs for r in self.explanations + self.examples) or any(
            c not in concepts for c in self.definitions + self.glossary
        ):
            raise ValueError("Unresolved source")
        if len(refs) != len(self.evidence) or len(concepts) != len(self.concepts):
            raise ValueError("Duplicate learning identifier")
        if any(c.definition and c.definition not in refs.get(c.reference_id, "") for c in self.concepts):
            raise ValueError("Unsupported definition")
        if len(self.assessment_blueprint) != 3 * len(self.objectives):
            raise ValueError("Invalid assessment coverage")
        for c in self.concepts + self.prerequisites:
            if c.name not in refs.get(c.reference_id, ""):
                raise ValueError("Unresolved candidate")
        coverage = {(o.objective_id, o.concept_id, o.reference_id): set() for o in self.objectives}
        if {o.concept_id for o in self.objectives} != set(concepts):
            raise ValueError("Unmapped concept")
        for i in self.assessment_blueprint:
            key = i.objective_id, i.concept_id, i.reference_id
            if (
                key not in coverage
                or concepts.get(i.concept_id) != i.reference_id
                or refs.get(i.reference_id) != i.answer_key
            ):
                raise ValueError("Invalid assessment dependency")
            coverage[key].add(i.purpose)
        if any(len(v) != 3 for v in coverage.values()):
            raise ValueError("Missing assessment phase")
        return self


DEFINITION = re.compile(r"^([^:.\n]{1,65}?)(?:\s+(?:is|are|means|refers to|denotes)\s+|:\s+)(.+)", re.I)
DEPENDENCY = re.compile(r"^(prerequisites?:|requires |builds on |related to )\s*(.+)", re.I)
DEPENDENT = re.compile(
    r"\b(figure|fig\.|diagram|chart|table|shown|above|below|illustration|see slide|equation)\b", re.I
)


def compile_topics(item, revision, result, now):
    groups = {}
    headings = {h["reference_id"]: h for h in result["sections"]}
    uncertain_headings = {
        b["reference_id"]
        for p in result["pages"]
        for b in p["blocks"]
        if b["kind"] == "heading" and b.get("uncertain")
    }
    for page in result["pages"]:
        for b in page["blocks"]:
            if b["kind"] in (
                "heading",
                "table",
                "notes",
                "caption",
                "running_header",
                "running_footer",
            ) or b.get("uncertain"):
                continue
            text = b["text"]
            if len(text) > 2000 or DEPENDENT.search(text) or not any(c.isalpha() for c in text):
                continue
            # Split unusually long sections on source boundaries so later
            # paragraphs still participate in candidate identification.
            groups.setdefault(b["section"], []).append((b, page["quality"]))
    for section, blocks in (
        (key, rows[i : i + 50]) for key, rows in groups.items() for i in range(0, len(rows), 50)
    ):
        heading = headings.get(section, {}) if section not in uncertain_headings else {}
        first = blocks[0][0]
        topic = uuid5(item.source_revision_id, f"{first['position']}:{first['order']}")
        concepts = []
        prerequisites = []
        objectives = []
        items = []
        evidence = []
        examples = []
        for b, _ in blocks:
            text = b["text"]
            ref = UUID(b["reference_id"])
            if match := DEPENDENCY.match(text):
                cue = match[1].lower()
                origin, score = (
                    ("weak", 0.35)
                    if cue.startswith("related")
                    else ("inferred", 0.7)
                    if cue.startswith("builds")
                    else ("explicit", 0.95)
                )
                prerequisites.append(
                    Candidate(name=match[2], reference_id=ref, origin=origin, confidence=score)
                )
            else:
                if re.match(r"^(?:example|for example|for instance)\b", text, re.I):
                    examples.append(ref)
                    evidence.append(Evidence(**{k: b[k] for k in Evidence.model_fields if k in b}))
                    continue
                match = DEFINITION.match(text)
                if not match and (len(text.split()) < 4 or len(text) < 18):
                    continue
                if match and len(match[2].strip()) < 3:
                    continue
                # Keep the source subject as a candidate, never use an entire
                # sentence or the answer itself as the prompt.
                subject = re.match(
                    r"^([^.,:;!?\n]{1,65}?)\s+(?:can|will|has|have|must|should|absorb|produce|contain|form|use|require|include|provide|move|cause|convert|help|transfer|store|release|depend|measure|occur|change|travel|make|create|consist|represent|involve|become|refer|need|determine|work|mean|grow|flow|transport|affect|lead|enable|support|carry|increase|decrease|describe|define|relate|explain|vary|show|allow|perform|protect|regulate|react|result|exist|play|give|control|develop|connect|apply|calculate|hold|serve|build|reflect|reduce|follow|interact|pass|act|maintain|influence|take|identify|remove|utilize|function|transform|generate)s?\b",
                    text,
                    re.I,
                )
                if not match and not subject and not re.search(r"[\u0900-\u097f].*(?:है|हैं|था|थे)[।.]?$", text):
                    continue
                name = (match[1] if match else subject[1] if subject else text.split()[0]).strip()
                if not name or name.lower() in (
                    "note",
                    "learning objective",
                    "objective",
                    "concept",
                ):
                    continue
                cid = uuid5(topic, f"{b['position']}:{b['order']}:{name}")
                concepts.append(
                    Concept(
                        concept_id=cid,
                        name=name,
                        reference_id=ref,
                        definition=match[2] if match else None,
                        confidence=0.9 if match else 0.55,
                        origin="explicit" if match else "inferred",
                    )
                )
                links = dict(concept_id=cid, reference_id=ref, objective_id=uuid5(cid, "recall"))
                target = name
                objectives.append(
                    Objective(
                        **links,
                        action=f"Define {name} in your own words."
                        if match
                        else f"State the main claim about {target} at {b['locator_kind']} {b['position']}, block {b['order']}.",
                    )
                )
                for purpose, prompt in [
                    ("diagnostic", f"What does the source say about {target}?"),
                    ("practice", f"Explain {target} using the cited text."),
                    ("reassessment", f"Recall the key point about {target} without quoting the passage."),
                ]:
                    items.append(Item(**links, purpose=purpose, prompt=prompt, answer_key=text))
                if re.search(r"\b(example|for instance)\b", text, re.I):
                    examples.append(ref)
            evidence.append(Evidence(**{k: b[k] for k in Evidence.model_fields if k in b}))

        if not concepts:
            continue
        definitions = [c.concept_id for c in concepts if c.definition]
        yield CLO(
            schema_version=1,
            section_reference=section,
            prerequisite_state="candidates" if prerequisites else "unknown",
            material_id=item.id,
            source_revision_id=item.source_revision_id,
            extraction_revision_id=revision,
            topic_id=topic,
            clo_id=uuid5(revision, str(topic)),
            content_revision=item.attempt,
            created_at=now,
            updated_at=now,
            title=heading.get("text") or concepts[0].name,
            title_origin="heading" if heading else "inferred",
            parent=heading.get("parent"),
            quality="partial" if any(q != "text" for _, q in blocks) or len(groups[section]) > 50 else "text",
            confidence=min(c.confidence for c in concepts),
            evidence=evidence,
            concepts=concepts,
            definitions=definitions,
            glossary=definitions,
            explanations=[c.reference_id for c in concepts],
            examples=examples,
            prerequisites=prerequisites,
            objectives=objectives,
            assessment_blueprint=items,
        )
