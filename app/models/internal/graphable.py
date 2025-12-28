from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional, Self

from pydantic import BaseModel, Field
from rdflib import RDF, BNode, Graph, URIRef
from rdflib.graph import _SubjectType


class Graphable(BaseModel, ABC):
    graph: Optional[Graph] = None
    subject: _SubjectType = Field(default_factory=BNode)

    model_config = {
        "arbitrary_types_allowed": True,
    }

    @classmethod
    @abstractmethod
    def rdf_type(self) -> URIRef: ...

    @abstractmethod
    def to_graph(self) -> Graph: ...

    @classmethod
    @abstractmethod
    def from_graph(
        cls,
        graph: Graph,
        subject: Optional[_SubjectType] = None,
    ) -> Self: ...

    def add_types_to_graph(self) -> None:
        if self.graph is None or self.subject is None:
            return

        for cls in self.__class__.mro():
            if cls is Graphable:
                continue
            if issubclass(cls, Graphable):
                self.graph.add(
                    (
                        self.subject,
                        RDF.type,
                        cls.rdf_type(),
                    )
                )
