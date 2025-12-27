from __future__ import annotations

from typing import Optional, Self, override

from rdflib import Graph, URIRef
from rdflib.graph import _SubjectType

from app.models.internal.graphable import Graphable
from app.namespaces import CARGO


class LogisticsObject(Graphable):
    subject: Optional[_SubjectType] = None
    graph: Optional[Graph] = None

    @override
    @classmethod
    def rdf_type(cls) -> URIRef:
        return CARGO.LogisticsObject

    @override
    @classmethod
    def from_graph(cls, graph: Graph, subject: Optional[_SubjectType] = None) -> Self:
        if subject is None:
            subject = next(graph.subjects())

        return cls(
            subject=subject,
            graph=graph,
        )

    @override
    def to_graph(self) -> Graph:
        raise NotImplementedError()
