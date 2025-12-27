from typing import Iterable

from pydantic import PlainValidator
from rdflib import Namespace, URIRef
from rdflib.namespace import split_uri


def OneOfValidator(allowed_values: Iterable[URIRef]) -> PlainValidator:
    allowed_values_set = set(allowed_values)

    def validate(value: URIRef) -> URIRef:
        if value not in allowed_values_set:
            raise ValueError(
                f"Value '{value}' is not one of the allowed values: {allowed_values_set}"
            )
        return value

    return PlainValidator(validate)


def NamespaceValidator(allowed_namespace: Namespace) -> PlainValidator:
    def validate(value: URIRef) -> URIRef:
        ns, _ = split_uri(value)
        if ns != str(allowed_namespace):
            raise ValueError(
                f"URI '{value}' is not in the allowed namespace: {allowed_namespace}"
            )
        return value

    return PlainValidator(validate)
