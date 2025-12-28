from typing import Optional

from rdflib.util import FORMAT_MIMETYPE_MAP

SUPPORTED_MIMETYPES = [
    mime_type for mime_types in FORMAT_MIMETYPE_MAP.values() for mime_type in mime_types
]


def get_mime_type_from_accept_header(value: str) -> Optional[str]:
    for mime_type in SUPPORTED_MIMETYPES:
        if mime_type in value:
            return mime_type
    return None
