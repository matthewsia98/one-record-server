from typing import List, Optional, Self, override

from rdflib import Graph
from rdflib.graph import _SubjectType

from app.models.activity_sequence import ActivitySequence
from app.models.internal.graphable import Graphable


class Booking(Graphable):
    activity_sequences: List[ActivitySequence]

    @override
    def to_graph(self) -> Graph:
        raise NotImplementedError()

    @override
    @classmethod
    def from_graph(cls, graph: Graph, subject: Optional[_SubjectType] = None) -> Self:
        raise NotImplementedError()
