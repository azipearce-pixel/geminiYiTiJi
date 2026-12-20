from __future__ import annotations

import json

import pytest

from aistudio_api.infrastructure.gateway.client import PreparedRequest
from aistudio_api.infrastructure.gateway.session import GatewaySession
from aistudio_api.infrastructure.gateway.streaming import StreamingGateway
from aistudio_api.infrastructure.gateway.wire_parser import parse_text_output


@pytest.mark.parametrize(
    "raw_text,expected_thought,expected_body",
    [
        ("[:thought inner draft :]Hello world", "inner draft", "Hello world"),
        (("[_thought step 1 ]_Result"), "step 1", "Result"),
        ("⌊thought plan A ⌋Answer A", "plan A", "Answer A"),
        ("<thought>alpha</thought>Beta", "alpha", "Beta"),
        ("【_thought cn draft _】正文", "cn draft", "正文"),
    ],
)
@pytest.mark.asyncio
async def test_inline_thought_tags_are_separated_in_stream_and_non_stream(
    raw_text: str, expected_thought: str, expected_body: str
) -> None:
    raw_candidate = [[[[None, raw_text]], "model"], 1]
    chunk_full = [[raw_candidate]]
    raw_payload = ")]}'\n" + json.dumps([[chunk_full]])

    output = parse_text_output(raw_payload)
    assert output.thinking == expected_thought
    assert output.text == expected_body

    # Split near the opening marker to exercise transport-chunk buffering.
    split_at = min(5, len(raw_text) - 1)
    chunk1 = [[[[[[None, raw_text[:split_at]]], "model"]]]]
    chunk2 = [[[[[[None, raw_text[split_at:]]], "model"], 1]]]
    session = GatewaySession()

    async def fake_stream(**_kwargs):
        yield ("status", 200)
        payload = ")]}'\n" + json.dumps([[chunk1, chunk2]])
        yield ("chunk", payload.encode("utf-8"))

    session.send_streaming_request = fake_stream  # type: ignore[method-assign]
    gateway = StreamingGateway(session=session)
    request = PreparedRequest(url="https://example.test", headers={}, body="[]")
    events = [
        event
        async for event in gateway.stream_chat(
            request=request, model="gemini-3.8-flash"
        )
    ]
    thoughts = "".join(str(value) for kind, value in events if kind == "thinking")
    bodies = "".join(str(value) for kind, value in events if kind == "body")
    assert thoughts == expected_thought
    assert bodies == expected_body
