from datetime import datetime, timezone
from typing import ClassVar, List, Optional, Self, override

from pydantic import Field, field_validator
from rdflib import RDF, XSD, BNode, Graph, Literal, URIRef
from rdflib.graph import _SubjectType

from app.models.error import Error
from app.models.internal.graphable import Graphable
from app.namespaces import API, CARGO


class Assessment(Graphable):
    STATUS_DICT: ClassVar = {
        "ASC": "Assessment Completion",
        "RFI": "Request for information",
        "RFS": "Request for screening",
        "DNL": "Do Not Load",
    }

    target: str
    status: str
    errors: List[str] = Field(default_factory=list)

    @field_validator("status")
    def check_status(cls, v: str) -> str:
        if v not in Assessment.STATUS_DICT:
            raise ValueError(
                f"status must be one of {list(Assessment.STATUS_DICT.keys())}"
            )
        return v

    @override
    @classmethod
    def rdf_type(cls) -> URIRef:
        return CARGO.LogisticsEvent

    @override
    @classmethod
    def from_graph(cls, graph: Graph, subject: Optional[_SubjectType] = None) -> Self:
        raise NotImplementedError()

    def to_logistics_event_graph(self) -> Graph:
        g = Graph()

        node = BNode()

        g.add((node, RDF.type, CARGO.LogisticsEvent))

        g.add(
            (
                node,
                CARGO.creationDate,
                Literal(
                    datetime.now(tz=timezone.utc),
                    datatype=XSD.dateTime,
                ),
            )
        )

        g.add(
            (
                node,
                CARGO.eventDate,
                Literal(
                    datetime.now(tz=timezone.utc),
                    datatype=XSD.dateTime,
                ),
            )
        )

        event_code = BNode()
        g.add((node, CARGO.eventCode, event_code))
        g.add((event_code, RDF.type, CARGO.CodeListElement))
        g.add((event_code, CARGO.code, Literal(self.status)))
        g.add(
            (
                event_code,
                CARGO.codeListName,
                Literal(Assessment.STATUS_DICT[self.status]),
            )
        )

        g.add((node, CARGO.eventName, Literal(Assessment.STATUS_DICT[self.status])))

        event_time_type = URIRef(CARGO.ACTUAL)
        g.add((node, CARGO.eventTimeType, event_time_type))
        g.add((event_time_type, RDF.type, CARGO.EventTimeType))

        g.add((node, CARGO.partialEventIndicator, Literal(False, datatype=XSD.boolean)))

        return g

    def to_verification_graph(self) -> Graph:
        g = Graph()

        node = BNode()

        g.add((node, RDF.type, API.Verification))

        g.add((node, API.hasLogisticsObject, URIRef(self.target)))

        for error in self.errors:
            error_graph = Error(title=error).to_graph()
            g += error_graph
            error_node = next(error_graph.subjects())
            g.add((node, API.hasError, error_node))

        g.add((node, API.hasRevision, Literal(1, datatype=XSD.positiveInteger)))

        return g

    @override
    def to_graph(self) -> Graph:
        return self.to_logistics_event_graph()
