import importlib.util
import io
import pathlib
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("sync_skills", pathlib.Path(__file__).with_name("sync-skills.py"))
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


class FakeResponse(io.BytesIO):
    headers = {"content-type": "text/event-stream", "mcp-session-id": "test"}


class StreamResponseTests(unittest.TestCase):
    def session(self):
        session = sync.Session.__new__(sync.Session)
        session.token, session.sid, session.n = "synthetic", None, 0
        return session

    def test_multiline_response_with_interleaved_notifications(self):
        response = FakeResponse(
            b': heartbeat\r\n\r\n'
            b'data: {"jsonrpc":"2.0","method":"notifications/progress"}\n\n'
            b'data: {"jsonrpc":"2.0","id":99,"result":"other"}\n\n'
            b'data: {"jsonrpc":"2.0",\n'
            b'data: "id":1,"result":{"value":"correct"}}\n\n'
            b'data: {"jsonrpc":"2.0","method":"notifications/progress"}\n\n'
        )
        with patch.object(sync.urllib.request, "urlopen", return_value=response):
            self.assertEqual(self.session().rpc("tools/call"), {"value": "correct"})
        self.assertTrue(response.closed)

    def test_end_without_response_is_actionable(self):
        response = FakeResponse(b'data: {"jsonrpc":"2.0","id":99,"result":"other"}\n\n')
        with patch.object(sync.urllib.request, "urlopen", return_value=response):
            with self.assertRaises(SystemExit):
                self.session().rpc("tools/call")

    def test_regular_json_still_works(self):
        response = FakeResponse(b'{"jsonrpc":"2.0","id":1,"result":{"value":42}}')
        response.headers = {"content-type": "application/json"}
        with patch.object(sync.urllib.request, "urlopen", return_value=response):
            self.assertEqual(self.session().rpc("tools/call"), {"value":42})


if __name__ == "__main__":
    unittest.main()
