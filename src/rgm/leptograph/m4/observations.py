"""Common source-observation, mention-grounding and as-of state primitives.

These primitives know nothing about a task adapter, learned model, or evaluator
label. Adapters translate parsed source mentions into these typed observations;
the common grounder applies the same prior-only, unique-candidate policy.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from numbers import Real
from typing import Iterable


@dataclass(frozen=True, order=True)
class ObservedStateRecord:
    story_id: str
    entity_id: str
    value: str
    observed_at: int | float
    source_event_id: str
    source_ref: str


@dataclass(frozen=True)
class ObservedStateResult:
    value: str | None
    witness_event_ids: tuple[str, ...]
    observed_at: int | None
    abstained: bool
    reason: str | None = None


@dataclass(frozen=True)
class MentionObservation:
    """Task-neutral source mention supplied to the shared L0 grounder."""
    event_id: str
    surface: str
    is_pronoun: bool
    observed_at: int | float
    source_ref: str
    grammatical_gender: str | None = None
    explicit_continuity: bool = False


@dataclass(frozen=True)
class MentionBinding:
    event_id: str
    entity_id: str
    antecedent_event_id: str
    observed_at: int | float
    source_ref: str
    target_kind: str


@dataclass(frozen=True)
class UnresolvedMention:
    event_id: str
    observed_at: int | float
    source_ref: str
    grammatical_gender: str | None
    candidate_entity_ids: tuple[str, ...]
    reason: str


@dataclass(frozen=True)
class MentionGroundingResult:
    bindings: tuple[MentionBinding, ...]
    unresolved: tuple[UnresolvedMention, ...]
    entity_gender_hints: tuple[tuple[str, str], ...]

    def entity_gender(self, entity_id: str) -> str | None:
        return dict(self.entity_gender_hints).get(entity_id)

    def bindings_for(self, entity_id: str) -> tuple[MentionBinding, ...]:
        return tuple(row for row in self.bindings if row.entity_id == entity_id)

    def has_ambiguous_mention_after(self, entity_id: str, observed_at: int | float) -> bool:
        gender = self.entity_gender(entity_id)
        if gender is None:
            return False
        return any(
            row.observed_at > observed_at
            and row.grammatical_gender == gender
            and entity_id in row.candidate_entity_ids
            for row in self.unresolved
        )


class ConservativeMentionGrounder:
    """Resolve only explicit names and uniquely compatible prior pronouns.

    The grounder never uses labels, future mentions, learned predictions,
    generic recency as a tie-break, or cross-story memory. A pronoun may follow
    the immediately preceding subject only when an explicit source continuity
    cue is present and its grammatical gender matches. Otherwise ambiguity is
    preserved rather than mutating source evidence.
    """

    @staticmethod
    def resolve(observations: Iterable[MentionObservation]) -> MentionGroundingResult:
        rows = tuple(observations)
        seen: set[str] = set()
        previous_time: int | float | None = None
        anchors: dict[str, list[tuple[str, str]]] = {}
        bindings: list[MentionBinding] = []
        unresolved: list[UnresolvedMention] = []
        genders: dict[str, str] = {}
        last_subject: tuple[str, str | None, str] | None = None

        for row in rows:
            if not isinstance(row, MentionObservation):
                raise TypeError("grounder inputs must be MentionObservation records")
            if not all((row.event_id, row.surface.strip(), row.source_ref)):
                raise ValueError("mention observations require event, surface and source identity")
            if row.event_id in seen:
                raise ValueError("duplicate mention event in one grounding sequence")
            seen.add(row.event_id)
            if (isinstance(row.observed_at, bool) or not isinstance(row.observed_at, Real)
                    or not math.isfinite(float(row.observed_at))):
                raise TypeError("mention observed_at must be a finite real number")
            if previous_time is not None and row.observed_at < previous_time:
                raise ValueError("mention observations must be supplied in source-time order")
            previous_time = row.observed_at
            gender = row.grammatical_gender
            if gender not in {None, "female", "male"}:
                raise ValueError("unsupported grammatical-gender cue")
            if not isinstance(row.explicit_continuity, bool):
                raise TypeError("explicit_continuity must be a boolean source cue")
            surface = row.surface.strip().casefold()

            if not row.is_pronoun:
                entity_id = surface
                bindings.append(MentionBinding(
                    row.event_id, entity_id, row.event_id, row.observed_at,
                    row.source_ref, "observed_name_anchor",
                ))
                if gender is not None:
                    previous_gender = genders.get(entity_id)
                    if previous_gender is not None and previous_gender != gender:
                        raise ValueError("conflicting gender hints for one named entity")
                    genders[entity_id] = gender
                    anchors.setdefault(gender, []).append((entity_id, row.event_id))
                last_subject = (entity_id, gender, row.event_id)
                continue

            candidates = anchors.get(gender, []) if gender is not None else []
            candidate_ids = tuple(sorted({entity_id for entity_id, _ in candidates}))
            if row.explicit_continuity:
                if last_subject is not None and gender is not None and last_subject[1] == gender:
                    entity_id, _subject_gender, antecedent_event_id = last_subject
                    bindings.append(MentionBinding(
                        row.event_id, entity_id, antecedent_event_id, row.observed_at,
                        row.source_ref, "discourse_continuity_coreference",
                    ))
                    last_subject = (entity_id, gender, row.event_id)
                else:
                    unresolved.append(UnresolvedMention(
                        row.event_id, row.observed_at, row.source_ref, gender,
                        candidate_ids, "continuity_antecedent_unavailable_or_gender_mismatch",
                    ))
                    last_subject = None
                continue

            if len(candidate_ids) == 1:
                entity_id = candidate_ids[0]
                antecedent_event_id = next(
                    event_id for candidate, event_id in reversed(candidates)
                    if candidate == entity_id
                )
                bindings.append(MentionBinding(
                    row.event_id, entity_id, antecedent_event_id, row.observed_at,
                    row.source_ref, "weak_coreference",
                ))
                last_subject = (entity_id, gender, row.event_id)
            else:
                unresolved.append(UnresolvedMention(
                    row.event_id, row.observed_at, row.source_ref, gender,
                    candidate_ids,
                    "no_compatible_anchor" if not candidate_ids else "ambiguous_gender_candidates",
                ))
                last_subject = None

        return MentionGroundingResult(
            tuple(bindings), tuple(unresolved), tuple(sorted(genders.items())),
        )


class ObservedStateLedger:
    """Append-only source state with story isolation and as-of retrieval."""

    SCHEMA = "leptograph-observed-state-ledger-v1"

    def __init__(self, records: Iterable[ObservedStateRecord] = ()) -> None:
        self._records: list[ObservedStateRecord] = []
        self._event_ids: set[tuple[str, str]] = set()
        for record in records:
            self.append(record)

    def append(self, record: ObservedStateRecord) -> None:
        if not all((record.story_id, record.entity_id, record.value,
                    record.source_event_id, record.source_ref)):
            raise ValueError("observed-state records require complete source identity")
        if (isinstance(record.observed_at, bool) or not isinstance(record.observed_at, Real)
                or not math.isfinite(float(record.observed_at))):
            raise TypeError("observed_at must be a finite real source time")
        key = (record.story_id, record.source_event_id)
        if key in self._event_ids:
            raise ValueError("duplicate source event in observed-state ledger")
        self._event_ids.add(key)
        self._records.append(record)

    def retrieve(self, story_id: str, entity_id: str, *, cutoff: int | float) -> ObservedStateResult:
        if not story_id or not entity_id:
            raise ValueError("story_id and entity_id are required")
        visible = [
            record for record in self._records
            if record.story_id == story_id
            and record.entity_id == entity_id
            and record.observed_at < cutoff
        ]
        if not visible:
            return ObservedStateResult(None, (), None, True,
                                       "no_prior_source_observations")
        latest_time = max(record.observed_at for record in visible)
        latest = [record for record in visible if record.observed_at == latest_time]
        values = {record.value for record in latest}
        if len(values) != 1:
            return ObservedStateResult(None, tuple(sorted(
                record.source_event_id for record in latest
            )), latest_time, True, "conflicting_observations_at_latest_time")
        value = next(iter(values))
        witnesses = tuple(sorted(record.source_event_id for record in latest))
        return ObservedStateResult(value, witnesses, latest_time, False)

    def snapshot(self) -> dict:
        return {
            "schema": self.SCHEMA,
            "records": [asdict(record) for record in self._records],
        }

    @classmethod
    def from_snapshot(cls, snapshot: dict) -> "ObservedStateLedger":
        if snapshot.get("schema") != cls.SCHEMA:
            raise ValueError("unsupported observed-state ledger snapshot")
        rows = snapshot.get("records")
        if not isinstance(rows, list):
            raise ValueError("observed-state snapshot records must be a list")
        return cls(ObservedStateRecord(**row) for row in rows)

    def __len__(self) -> int:
        return len(self._records)
