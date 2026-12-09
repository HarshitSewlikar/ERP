"""drf-spectacular post-processing: the published schema shows the envelope the API really sends."""

import re

from drf_spectacular.openapi import AutoSchema
from drf_spectacular.utils import extend_schema
from rest_framework import serializers


class PathSchema(AutoSchema):
    """Operation ids include the path, so one view mounted twice does not collide."""

    def get_operation_id(self):
        token = re.sub(r"[^A-Za-z0-9]+", "_", self.path).strip("_")
        return f"{token}_{self.method.lower()}"


class JsonDocument(serializers.Serializer):
    """A JSON object whose fields are checked in the service, not in a serializer."""

    class Meta:
        ref_name = "JsonDocument"


def documented(tag: str):
    """Publish an APIView. Each method gets its own operation id so list and detail do not collide."""

    def wrap(cls):
        for name in ("get", "post", "patch", "delete"):
            func = cls.__dict__.get(name)
            if func is None:
                continue
            request = None if name in {"get", "delete"} else JsonDocument
            wrapped = extend_schema(
                tags=[tag],
                request=request,
                responses={200: JsonDocument, 201: JsonDocument, 204: None},
            )(func)
            setattr(cls, name, wrapped)
        return cls

    return wrap


ERROR_SCHEMA = {
    "type": "object",
    "required": ["ok", "error"],
    "properties": {
        "ok": {"type": "boolean", "enum": [False]},
        "error": {
            "type": "object",
            "required": ["code", "message", "details", "request_id"],
            "properties": {
                "code": {"type": "string"},
                "message": {"type": "string"},
                "details": {"type": "object", "additionalProperties": True},
                "request_id": {"type": "string"},
            },
        },
    },
}


def _is_enveloped(schema: dict, components: dict) -> bool:
    if "$ref" in schema:
        schema = components.get(schema["$ref"].rsplit("/", 1)[-1], {})
    return "ok" in schema.get("properties", {})


def wrap_in_envelope(result, generator, request, public):
    components = result.setdefault("components", {}).setdefault("schemas", {})
    components["ErrorEnvelope"] = ERROR_SCHEMA
    error_ref = {"$ref": "#/components/schemas/ErrorEnvelope"}
    for path_item in result.get("paths", {}).values():
        for operation in path_item.values():
            responses = operation.get("responses", {})
            for status, response in responses.items():
                content = response.get("content", {}).get("application/json")
                if content is None:
                    continue
                if str(status).startswith("2"):
                    schema = content.get("schema", {})
                    if not _is_enveloped(schema, components):
                        content["schema"] = {
                            "type": "object",
                            "required": ["ok", "data", "meta"],
                            "properties": {
                                "ok": {"type": "boolean", "enum": [True]},
                                "data": schema,
                                "meta": {"type": "object", "additionalProperties": True},
                            },
                        }
                else:
                    content["schema"] = error_ref
            responses.setdefault(
                "default",
                {
                    "description": "Error",
                    "content": {"application/json": {"schema": error_ref}},
                },
            )
    return result
