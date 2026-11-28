"""Source-observed state ledger, independent of learned prediction.

The ledger stores only explicitly grounded observations. It does not infer entity
identity, consult learned transitions, or consume evaluator labels.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable


@dataclass(frozen=True, order=True)
class ObservedStateRecord:
    story_id: str
    entity_id: str
    value: str
    observed_at: int
    source_event_id: str
    source_ref: str


@dataclass(frozen=True)
class ObservedStateResult:
    value: str | None
    witness_event_ids: tuple[str, ...]
    observed_at: int | None
    abstained: bool
    reason: str | None = None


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
        if not isinstance(record.observed_at, int):
            raise TypeError("observed_at must be an integer source time")
        key = (record.story_id, record.source_event_id)
        if key in self._event_ids:
            raise ValueError("duplicate source event in observed-state ledger")
        self._event_ids.add(key)
        self._records.append(record)

    def retrieve(self, story_id: str, entity_id: str, *, cutoff: int) -> ObservedStateResult:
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
        witnesses = tuple(sorted(
            record.source_event_id for record in visible if record.value == value
        ))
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
