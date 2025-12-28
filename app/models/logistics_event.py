from datetime import datetime, timezone
from typing import Annotated, Self, override

from pydantic import Field
from rdflib import RDF, XSD, BNode, Graph, Literal, URIRef
from rdflib.graph import _SubjectType

from app.models.code_list_element import CodeListElement
from app.models.internal.graphable import Graphable
from app.models.logistics_object import LogisticsObject
from app.models.organization import Organization
from app.namespaces import CARGO
from app.validators.uri_validator import OneOfValidator


class LogisticsEvent(Graphable):
    event_for: LogisticsObject
    creation_date: datetime = Field(
        default_factory=lambda: datetime.now(tz=timezone.utc)
    )
    event_date: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    event_code: CodeListElement
    event_name: str
    event_time_type: Annotated[
        URIRef,
        OneOfValidator(
            [
                CARGO.ACTUAL,
                CARGO.ESTIMATED,
                CARGO.SCHEDULED,
            ]
        ),
    ]
    recording_organization: Organization
    partial_event_indicator: bool = False

    @override
    @classmethod
    def rdf_type(cls) -> URIRef:
        return CARGO.LogisticsEvent

    @override
    def to_graph(self) -> Graph:
        self.graph = g = Graph()

        subject = self.subject = self.subject or BNode()

        self.add_types_to_graph()

        logistics_object_graph = self.event_for.to_graph()
        g += logistics_object_graph
        logistics_object_node = next(logistics_object_graph.subjects())
        g.add((subject, CARGO.eventFor, logistics_object_node))

        g.add(
            (
                subject,
                CARGO.creationDate,
                Literal(
                    self.creation_date,
                    datatype=XSD.dateTime,
                ),
            )
        )

        g.add(
            (
                subject,
                CARGO.eventDate,
                Literal(
                    self.event_date,
                    datatype=XSD.dateTime,
                ),
            )
        )

        event_code_graph = self.event_code.to_graph()
        g += event_code_graph
        event_code_node = next(event_code_graph.subjects())
        g.add((subject, CARGO.eventCode, event_code_node))

        g.add((subject, CARGO.eventName, Literal(self.event_name)))

        g.add((subject, CARGO.eventTimeType, self.event_time_type))
        g.add((self.event_time_type, RDF.type, CARGO.EventTimeType))

        recording_organization_graph = self.recording_organization.to_graph()
        g += recording_organization_graph
        recording_organization_node = next(recording_organization_graph.subjects())
        g.add((subject, CARGO.recordingOrganization, recording_organization_node))

        g.add(
            (
                subject,
                CARGO.partialEventIndicator,
                Literal(
                    self.partial_event_indicator,
                    # datatype=XSD.boolean,
                ),
            )
        )

        return g

    @override
    @classmethod
    def from_graph(cls, graph: Graph, subject: _SubjectType) -> Self:
        raise NotImplementedError()
