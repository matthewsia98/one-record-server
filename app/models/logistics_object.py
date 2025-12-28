from __future__ import annotations

from typing import Optional, Self, override

from rdflib import BNode, Graph, URIRef
from rdflib.graph import _SubjectType

from app.models.internal.graphable import Graphable
from app.namespaces import CARGO


class LogisticsObject(Graphable):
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
        g = self.graph = Graph()

        self.subject = self.subject or BNode()

        self.add_types_to_graph()

        return g
