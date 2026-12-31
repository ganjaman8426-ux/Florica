from app import streams


class FakeRedis:
    def __init__(self):
        self.streams = {}
        self.groups = {}
        self.kv = {}
        self._n = 0

    def xadd(self, stream, fields):
        self._n += 1
        mid = f"{self._n}-0"
        self.streams.setdefault(stream, []).append((mid, dict(fields)))
        return mid

    def xgroup_create(self, stream, group, id="0", mkstream=False):
        self.groups.setdefault((stream, group), {"last": id})

    def xreadgroup(self, group, consumer, streams, count=10, block=0):
        out = []
        for stream, _ in streams.items():
            last = self.groups.get((stream, group), {}).get("last", "0-0")
            msgs = [(m, f) for m, f in self.streams.get(stream, []) if m > last]
            out.append([stream, msgs[:count]])
        return out

    def xack(self, stream, group, *ids):
        return len(ids)

    def set(self, key, value, ex=None):
        self.kv[key] = value

    def get(self, key):
        return self.kv.get(key)

    def exists(self, key):
        return 1 if key in self.kv else 0


def test_stream_for():
    assert streams.stream_for("order.created") == "florica:orders"
    assert streams.stream_for("escrow.released") == "florica:escrow"
    assert streams.stream_for("report.approved") == "florica:reports"


def test_publish_routes_to_stream():
    client = FakeRedis()
    mid = streams.publish(client, "order.created", {"order_id": "o1"})
    assert mid == "1-0"
    entry = client.streams["florica:orders"][0][1]
    assert entry["event_type"] == "order.created"
    assert "order_id" in entry["payload"]


def test_idempotency_dedup():
    client = FakeRedis()
    handler = lambda e: None
    entry = {"event_id": "e1", "event_type": "order.created"}
    assert streams.process_message(client, "florica:orders", "g", "c", "1-0", entry, handler) == "processed"
    assert streams.process_message(client, "florica:orders", "g", "c", "1-0", entry, handler) == "duplicate"


def test_retry_then_dlq():
    client = FakeRedis()

    def fail(e):
        raise RuntimeError("boom")

    for i in range(3):
        assert streams.process_message(
            client, "florica:orders", "g", "c", f"{i + 1}-0",
            {"event_id": "e2", "retry_count": str(i)}, fail,
        ) == "retry"
    assert streams.process_message(
        client, "florica:orders", "g", "c", "4-0",
        {"event_id": "e2", "retry_count": "3"}, fail,
    ) == "dlq"
    assert "florica:dlq" in client.streams
