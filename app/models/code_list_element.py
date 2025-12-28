from typing import Optional, Self, override

from rdflib import BNode, Graph, Literal
from rdflib.graph import _SubjectType

from app.models.internal.graphable import Graphable
from app.namespaces import CARGO


class CodeListElement(Graphable):
    code: str
    code_description: Optional[str] = None
    code_level: Optional[int] = None
    code_list_name: str
    code_list_reference: Optional[str] = None
    code_list_version: Optional[str] = None

    @override
    @classmethod
    def rdf_type(cls) -> str:
        return CARGO.CodeListElement

    @override
    def to_graph(self) -> Graph:
        g = Graph()

        self.subject = self.subject or BNode()
        subject = self.subject

        self.add_types_to_graph()

        g.add((subject, CARGO.code, Literal(self.code)))

        if self.code_description:
            g.add((subject, CARGO.codeDescription, Literal(self.code_description)))

        if self.code_level:
            g.add((subject, CARGO.codeLevel, Literal(self.code_level)))

        g.add((subject, CARGO.codeListName, Literal(self.code_list_name)))

        if self.code_list_reference:
            g.add((subject, CARGO.codeListReference, Literal(self.code_list_reference)))

        if self.code_list_version:
            g.add((subject, CARGO.codeListVersion, Literal(self.code_list_version)))

        return g

    @override
    @classmethod
    def from_graph(cls, graph: Graph, subject: Optional[_SubjectType] = None) -> Self:
        raise NotImplementedError()
