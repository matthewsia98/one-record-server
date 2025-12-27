from __future__ import annotations

from typing import Optional, Self, override

from rdflib import RDF, BNode, Graph, Literal, URIRef
from rdflib.graph import _SubjectType

from app.models.internal.graphable import Graphable
from app.models.logistics_agent import LogisticsAgent
from app.namespaces import CARGO


class Organization(LogisticsAgent):
    name: str

    @override
    @classmethod
    def rdf_type(self) -> URIRef:
        return CARGO.Organization

    @override
    @classmethod
    def from_graph(cls, g: Graph, subject: Optional[_SubjectType] = None) -> Self:
        raise NotImplementedError()

    @override
    def to_graph(self) -> Graph:
        g = Graph()

        subject = self.subject or BNode()

        for cls in self.__class__.mro():
            if cls is Graphable:
                continue
            if issubclass(cls, Graphable):
                g.add((subject, RDF.type, cls.rdf_type()))

        g.add((subject, CARGO.name, Literal(self.name)))

        return g
