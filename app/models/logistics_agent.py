from typing import Optional, Self, override

from rdflib import Graph, URIRef
from rdflib.graph import _SubjectType

from app.models.logistics_object import LogisticsObject
from app.namespaces import CARGO


class LogisticsAgent(LogisticsObject):
    @override
    @classmethod
    def rdf_type(cls) -> URIRef:
        return CARGO.LogisticsAgent

    @override
    def to_graph(self) -> Graph:
        raise NotImplementedError()

    @override
    @classmethod
    def from_graph(cls, graph: Graph, subject: Optional[_SubjectType] = None) -> Self:
        raise NotImplementedError()
