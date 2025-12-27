from datetime import datetime
from typing import Annotated, Optional, Self, override

from rdflib import Graph, URIRef
from rdflib.graph import _SubjectType

from app.models.internal.graphable import Graphable
from app.namespaces import CARGO
from app.validators.uri_validator import OneOfValidator


class MovementTime(Graphable):
    movement_time_type: Annotated[
        URIRef,
        OneOfValidator(
            [
                CARGO.ACTUAL,
                CARGO.ESTIMATED,
                CARGO.SCHEDULED,
            ]
        ),
    ]
    movement_timestamp: datetime

    @override
    def to_graph(self) -> Graph:
        raise NotImplementedError()

    @override
    @classmethod
    def from_graph(cls, graph: Graph, subject: Optional[_SubjectType] = None) -> Self:
        raise NotImplementedError()
