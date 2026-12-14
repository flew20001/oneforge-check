import json
import unittest
from http.client import HTTPConnection
from threading import Thread
from app import local_server


class WorkspaceHTTP(unittest.TestCase):
    def setUp(self):
        self.server = local_server()
        worker = Thread(target=self.server.serve_forever, args=(0.02,), daemon=True)
        worker.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(worker.join, 2)
        self.addCleanup(self.server.shutdown)

    def request(self, method="GET", body=None):
        conn = HTTPConnection(*self.server.server_address, timeout=3)
        try:
            conn.request(method, "/workspaces", body, {"Content-Type":"application/json"})
            response = conn.getresponse()
            self.assertEqual(response.getheader("Content-Type"), "application/json")
            return response.status, json.load(response)
        finally:
            conn.close()

    def test_create_and_read(self):
        self.assertEqual(self.request(), (200, []))
        self.assertEqual(self.request("POST", '{"name":" Blue "}'), (201, {"name":"Blue"}))
        self.assertEqual(self.request(), (200, ["Blue"]))

    def test_case_variant_preserves_original(self):
        self.assertEqual(self.request("POST", '{"name":"Blue"}')[0], 201)
        self.assertEqual(self.request("POST", '{"name":" blue "}')[0], 409)
        self.assertEqual(self.request(), (200, ["Blue"]))

    def test_rejected_inputs_leave_list_empty(self):
        for body in ["{", "null", '{"name":"  "}']:
            self.assertEqual(self.request("POST", body)[0], 400)
        self.assertEqual(self.request(), (200, []))
