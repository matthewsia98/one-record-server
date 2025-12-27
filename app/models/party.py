from typing import Annotated, Optional, Self, override

from rdflib import Graph, URIRef
from rdflib.graph import _SubjectType

from app.models.internal.graphable import Graphable
from app.namespaces import CARGO, CODELISTS
from app.validators.uri_validator import NamespaceValidator


class Party(Graphable):
    # party_details: LogisticsAgent
    party_role: Annotated[URIRef, NamespaceValidator(CODELISTS.ParticipantIdentifier)]

    @override
    @classmethod
    def rdf_type(cls) -> URIRef:
        return CARGO.Party

    @override
    def to_graph(self) -> Graph:
        raise NotImplementedError()

    @override
    @classmethod
    def from_graph(cls, graph: Graph, subject: Optional[_SubjectType] = None) -> Self:
        raise NotImplementedError()
