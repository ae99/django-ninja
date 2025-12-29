from ninja import NinjaAPI, Schema
from ninja.testing import TestClient


def test_sse_streaming_response():
    api = NinjaAPI(openapi_version="3.2.0")

    class StreamItem(Schema):
        id: int

    @api.get("/stream", response=StreamItem)
    def stream(request):
        yield {"id": 1}
        yield {"id": 2}

    client = TestClient(api)
    response = client.get("/stream")

    assert response.streaming is True
    assert response["Content-Type"].startswith("text/event-stream")
    assert response["Cache-Control"] == "no-cache"
    assert response["X-Accel-Buffering"] == "no"
    assert (
        response.content
        == b'data: {"id": 1}\n\n'
        + b'data: {"id": 2}\n\n'
    )


def test_sse_openapi_schema_item_schema():
    api = NinjaAPI(openapi_version="3.2.0")

    class OpenAPIItem(Schema):
        id: int

    @api.get("/stream", response=OpenAPIItem)
    def stream(request):
        yield {"id": 1}

    schema = api.get_openapi_schema()

    assert schema["openapi"] == "3.2.0"
    response = schema["paths"]["/api/stream"]["get"]["responses"][200]
    media = response["content"]["text/event-stream"]

    assert "itemSchema" in media
    item_schema = media["itemSchema"]
    data_schema = item_schema["properties"]["data"]

    assert item_schema["type"] == "object"
    assert item_schema["required"] == ["data"]
    assert data_schema["contentMediaType"] == "application/json"
    assert data_schema["contentSchema"] == {"$ref": "#/components/schemas/OpenAPIItem"}
