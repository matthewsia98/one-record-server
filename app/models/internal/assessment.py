from datetime import datetime
from typing import ClassVar, List

from pydantic import BaseModel, Field, field_validator
from rdflib import RDF, XSD, BNode, Graph, Literal, URIRef

from app.models.code_list_element import CodeListElement
from app.models.error import Error
from app.models.logistics_event import LogisticsEvent
from app.models.logistics_object import LogisticsObject
from app.models.organization import Organization
from app.namespaces import API, CARGO


class Assessment(BaseModel):
    STATUS_DICT: ClassVar = {
        "ASC": "Assessment Completion",
        "RFI": "Request for information",
        "RFS": "Request for screening",
        "DNL": "Do Not Load",
    }

    target: str
    status: str
    date_assessed: datetime
    errors: List[str] = Field(default_factory=list)

    @field_validator("status")
    def check_status(cls, v: str) -> str:
        if v not in Assessment.STATUS_DICT:
            raise ValueError(
                f"status must be one of {list(Assessment.STATUS_DICT.keys())}"
            )
        return v

    def to_logistics_event_graph(self) -> Graph:
        e = LogisticsEvent(
            event_for=LogisticsObject(subject=URIRef(self.target)),
            event_date=self.date_assessed,
            event_code=CodeListElement(
                code=self.status,
                code_list_name=Assessment.STATUS_DICT[self.status],
            ),
            event_name=Assessment.STATUS_DICT[self.status],
            event_time_type=CARGO.ACTUAL,
            recording_organization=Organization(
                name="ACME Corporation",
            ),
            partial_event_indicator=False,
        )

        g = e.to_graph()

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
