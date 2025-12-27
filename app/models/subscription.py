from __future__ import annotations

from datetime import datetime
from typing import Annotated, Optional, Self, override

from pydantic import SerializationInfo, model_serializer
from rdflib import RDF, XSD, BNode, Graph, Literal, URIRef
from rdflib.graph import _SubjectType

from app.models.internal.graphable import Graphable
from app.namespaces import API, CARGO
from app.validators.uri_validator import OneOfValidator


class Subscription(Graphable):
    # id: URIRef
    subscriber: URIRef
    topic_type: Annotated[
        URIRef,
        OneOfValidator(
            [
                API.LOGISTICS_OBJECT_TYPE,
                API.LOGISTICS_OBJECT_IDENTIFIER,
            ]
        ),
    ]
    topic: str
    description: Optional[str] = None
    expires_at: Optional[datetime] = None
    send_lo_body: Optional[bool] = None
    include_subscription_event_type: Optional[str] = None
    notify_request_status_change: Optional[bool] = None

    @override
    @classmethod
    def rdf_type(cls) -> URIRef:
        return API.Subscription

    @override
    @classmethod
    def from_graph(cls, graph: Graph, subject: Optional[_SubjectType] = None) -> Self:
        raise NotImplementedError()

    @override
    def to_graph(self) -> Graph:
        # node = BNode(str(self.id))
        node = BNode()
        g = Graph(bind_namespaces="none")
        g.bind("cargo", CARGO._NS)
        g.bind("api", API._NS)

        g.add((node, RDF.type, API.Subscription))
        # g.add((node, API.hasContentType, Literal(content_type)))
        g.add(
            (
                node,
                API.hasSubscriber,
                self.subscriber,
            )
        )
        g.add((node, API.hasTopicType, self.topic_type))
        g.add((node, API.includeSubscriptionEventType, API.LOGISTICS_OBJECT_UPDATED))
        g.add((node, API.includeSubscriptionEventType, API.LOGISTICS_OBJECT_CREATED))
        g.add((node, API.includeSubscriptionEventType, API.LOGISTICS_EVENT_RECEIVED))
        g.add((node, API.hasTopic, Literal(self.topic, datatype=XSD.anyURI)))

        return g

    @model_serializer(mode="plain")
    def serialize_model(self, info: SerializationInfo):
        if info.context is not None:
            format = info.context.get("format", "json-ld")
        else:
            format = "json-ld"
        # content_type = rdflib.util.FORMAT_MIMETYPE_MAP.get(format)[0]

        g = self.to_graph()

        return g.serialize(
            format=format,
            context={
                "cargo": CARGO._NS,
                "api": API._NS,
            },
        )
