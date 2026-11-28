"""M4 task semantics, adaptive architecture primitives, and H0/H1 hierarchy APIs."""

from .soe_bridge import (
    H0_CONTRACT_VERSION,
    H0_DEFAULT_EDGES,
    H0_LEVEL_ROLES,
    SOEHierarchyBridge,
    SOEStateLayout,
    make_h0_chain_spec,
    make_native_level_spec,
)
from .p6_runtime import P6RuntimeCoupler
from .learning import (
    ContextTransitionLearner, ErrorChannel, EligibilityEvent, EligibilityLedger,
    EventRolePattern, LearningRuntime, LearningSignals, Level0FeaturePredictor,
    NaryEventRoleLearner,
    RelationPattern, SemanticRelationLearner, TargetObservation,
    TargetSchema, TemporalCreditLearner,
)
from .evidence import DerivedEvidence, EvidenceStore, EvidenceSummary, NaryEvent, Participant
from .observations import (\n    ConservativeMentionGrounder, MentionBinding, MentionGroundingResult,\n    MentionObservation, ObservedStateLedger, ObservedStateRecord,\n    ObservedStateResult, UnresolvedMention,\n)
from .hierarchical import (
    AbstractPrediction,
    H1_SCHEMA_VERSION,
    CanonicalRelationStore,
    CompositeLifecycle,
    create_hla_adapter,
    create_hlb_adapter,
    EvaluationPartition,
    HLAAdapter,
    HLBAdapter,
    HierarchicalEvaluationRunner,
    HierarchicalRuntimeDirector,
    LinearReadout,
    ReadoutExample,
)

__all__ = [
    "H0_CONTRACT_VERSION", "H0_DEFAULT_EDGES", "H0_LEVEL_ROLES",
    "SOEHierarchyBridge", "SOEStateLayout", "make_h0_chain_spec",
    "make_native_level_spec", "AbstractPrediction", "H1_SCHEMA_VERSION", "CanonicalRelationStore",
    "CompositeLifecycle", "create_hla_adapter", "create_hlb_adapter",
    "EvaluationPartition", "HLAAdapter", "HLBAdapter",
    "HierarchicalEvaluationRunner", "HierarchicalRuntimeDirector",
    "LinearReadout", "ReadoutExample", "P6RuntimeCoupler",
    "DerivedEvidence", "EvidenceStore", "EvidenceSummary", "NaryEvent", "Participant",
    "ConservativeMentionGrounder", "MentionBinding", "MentionGroundingResult",\n    "MentionObservation", "ObservedStateLedger", "ObservedStateRecord",\n    "ObservedStateResult", "UnresolvedMention",
    "ContextTransitionLearner", "ErrorChannel", "EligibilityEvent", "EligibilityLedger",
    "EventRolePattern", "LearningRuntime", "LearningSignals", "Level0FeaturePredictor",
    "NaryEventRoleLearner",
    "RelationPattern", "SemanticRelationLearner", "TargetObservation",
    "TargetSchema", "TemporalCreditLearner",
]
