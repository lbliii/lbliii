# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["bengal-zoomies==0.3.3"]
# ///
from time import monotonic
from zoomies import QuicConfiguration, QuicConnection
from zoomies.events import H3DataReceived, H3HeadersReceived
from zoomies.h3 import H3Connection

ADDR = ("127.0.0.1", 4433)

# Ephemeral, local test identity. No keys ship in this example.
from pathlib import Path
import subprocess
import tempfile

with tempfile.TemporaryDirectory() as folder:
    certfile, keyfile = Path(folder) / "cert.pem", Path(folder) / "key.pem"
    subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt",
                    "ec_paramgen_curve:prime256v1", "-keyout", str(keyfile),
                    "-out", str(certfile), "-days", "1", "-nodes", "-subj", "/CN=localhost"], check=True)
    cert, key = certfile.read_bytes(), keyfile.read_bytes()

def transfer(sender: QuicConnection, receiver: QuicConnection) -> list:
    """Move datagrams from sender to receiver, return events."""
    print("Client → server" if sender is client_quic else "Server → client")
    events = []
    for dg in sender.send_datagrams(now=monotonic()):
        print("  Datagram", len(dg), "bytes")
        events.extend(receiver.datagram_received(dg, ADDR, now=monotonic()))
    return events


def h3_events(quic_events: list, h3: H3Connection) -> list:
    """Feed QUIC events into H3, return H3 events."""
    out = []
    for evt in quic_events:
        out.extend(h3.handle_event(evt))
    return out


# --- Create connections ---

server_quic = QuicConnection(QuicConfiguration(certificate=cert, private_key=key))
client_quic = QuicConnection(
    QuicConfiguration(is_client=True, ca_certs=cert, server_name="localhost")
)

h3_client = H3Connection(sender=client_quic)
h3_server = H3Connection(sender=server_quic)

# --- QUIC handshake ---

client_quic.connect()
transfer(client_quic, server_quic)
transfer(server_quic, client_quic)
transfer(client_quic, server_quic)
transfer(server_quic, client_quic)
print("Handshake complete")

# --- Client sends GET /hello ---

h3_client.send_headers(
    stream_id=0,
    headers=[
        (b":method", b"GET"),
        (b":path", b"/hello"),
        (b":scheme", b"https"),
        (b":authority", b"localhost"),
    ],
    end_stream=True,
)

# --- Server receives and responds ---

server_events = h3_events(transfer(client_quic, server_quic), h3_server)
for evt in server_events:
    if isinstance(evt, H3HeadersReceived):
        headers = dict(evt.headers)
        print(f"Server received: {headers[b':method'].decode()} {headers[b':path'].decode()}")

h3_server.send_headers(
    stream_id=0,
    headers=[(b":status", b"200"), (b"content-type", b"text/plain")],
    end_stream=False,
)
h3_server.send_data(stream_id=0, data=b"Hello from Zoomies!", end_stream=True)

# --- Client receives response ---

# Hold the actual reply outside the client. Reading the send queue drains it.
pending = list(server_quic.send_datagrams(now=monotonic()))
assert pending
print("Server → client")
print("Reply held | client has no HTTP status yet")
client_events = []
for packet in pending:
    print("  Datagram", len(packet), "bytes")
    events = client_quic.datagram_received(packet, ADDR, now=monotonic())
    client_events.extend(h3_events(events, h3_client))
assert any(isinstance(e, H3HeadersReceived) and dict(e.headers)[b":status"] == b"200"
           for e in client_events)
for evt in client_events:
    if isinstance(evt, H3HeadersReceived):
        status = dict(evt.headers)[b":status"].decode()
        print(f"Client received: HTTP/3 {status}")
    elif isinstance(evt, H3DataReceived):
        print(f"Body: {evt.data.decode()}")

# --- Close ---

client_quic.close(error_code=0, reason="done")
transfer(client_quic, server_quic)
print("Done.")
