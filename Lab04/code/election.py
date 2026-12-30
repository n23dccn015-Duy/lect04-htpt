"""Mini Bully election: each node has its own thread and TCP listening socket.

The static peer address list is a bootstrap directory, not shared election state.
No third-party dependencies are required.
"""
import json
import socket
import threading
import time


class ElectionNode(threading.Thread):
    def __init__(self, node_id, logger):
        super().__init__(name=f"P{node_id}", daemon=True)
        self.node_id = node_id
        self.logger = logger
        self.listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.listener.bind(("127.0.0.1", 0))
        self.listener.listen(12)
        self.listener.settimeout(0.05)
        self.address = self.listener.getsockname()
        self.peers = {}   # populated before threads start: Pid -> (ip, port)
        self.stop_event = threading.Event()
        self.leader = 5
        self.last_heartbeat = time.monotonic()
        self.last_sent_heartbeat = 0.0
        self.electing = False
        self.higher_ok = False
        self.deadline = 0.0
        # Stagger timeouts so P2 starts, matching the lecture's sample trace.
        self.heartbeat_timeout = {1: 1.8, 2: 0.85, 3: 1.55, 4: 1.5, 5: 1.5}[node_id]

    def log(self, message):
        self.logger(f"[P{self.node_id}] {message}")

    def send(self, target, kind, **data):
        payload = {"type": kind, "sender": self.node_id, **data}
        try:
            with socket.create_connection(self.peers[target], timeout=0.12) as sock:
                sock.settimeout(0.12)
                sock.sendall((json.dumps(payload) + "\n").encode("utf-8"))
            return True
        except OSError:
            return False  # A crashed node cannot answer; the timer handles it.

    def start_election(self):
        self.electing = True
        self.higher_ok = False
        self.deadline = time.monotonic() + 0.43
        higher = sorted(n for n in self.peers if n > self.node_id)
        if higher:
            self.log("Send ELECTION -> " + ", ".join(f"P{n}" for n in higher))
            for n in higher:
                self.send(n, "ELECTION")
        else:
            self.become_leader()

    def become_leader(self):
        self.electing = False
        self.higher_ok = False
        self.leader = self.node_id
        self.last_heartbeat = time.monotonic()
        self.last_sent_heartbeat = 0.0
        self.log("Timeout waiting for higher IDs -> NEW LEADER!")
        targets = sorted(n for n in self.peers if n < self.node_id)
        self.log("Broadcast COORDINATOR victory to " + ", ".join(f"P{n}" for n in targets))
        for n in targets:
            self.send(n, "COORDINATOR", leader=self.node_id)

    def handle(self, message):
        kind, sender = message.get("type"), message.get("sender")
        now = time.monotonic()
        if kind == "HEARTBEAT":
            if message.get("leader") == self.leader:
                self.last_heartbeat = now
        elif kind == "ELECTION" and isinstance(sender, int):
            if sender < self.node_id:
                self.log(f"Recv ELECTION from P{sender} -> Reply OK")
                self.send(sender, "OK")
                if self.leader == self.node_id:
                    self.send(sender, "COORDINATOR", leader=self.node_id)
                elif not self.electing:
                    self.start_election()
        elif kind == "OK" and isinstance(sender, int):
            if self.electing and sender > self.node_id:
                if not self.higher_ok:
                    self.log(f"Recv OK from P{sender}; wait for COORDINATOR")
                self.higher_ok = True
                self.deadline = now + 1.35
        elif kind == "COORDINATOR":
            winner = message.get("leader")
            if isinstance(winner, int) and winner >= self.node_id:
                self.leader = winner
                self.electing = False
                self.higher_ok = False
                self.last_heartbeat = now
                self.log(f"Recv COORDINATOR -> P{winner} is leader")

    def tick(self):
        now = time.monotonic()
        if self.leader == self.node_id:
            if now - self.last_sent_heartbeat >= 0.18:
                self.last_sent_heartbeat = now
                for peer in self.peers:
                    if peer < self.node_id:
                        self.send(peer, "HEARTBEAT", leader=self.node_id)
        elif self.electing:
            if now >= self.deadline:
                if self.higher_ok:
                    self.log("No COORDINATOR received -> retry election")
                    self.start_election()
                else:
                    self.become_leader()
        elif now - self.last_heartbeat >= self.heartbeat_timeout:
            self.log(f"Timeout detected! Leader P{self.leader} unavailable; initiating election")
            self.start_election()

    def run(self):
        try:
            while not self.stop_event.is_set():
                try:
                    conn, _ = self.listener.accept()
                except socket.timeout:
                    self.tick()
                    continue
                except OSError:
                    break
                with conn:
                    conn.settimeout(0.2)
                    try:
                        content = bytearray()
                        while b"\n" not in content and len(content) < 4096:
                            part = conn.recv(4096)
                            if not part:
                                break
                            content.extend(part)
                        message = json.loads(content.split(b"\n", 1)[0].decode("utf-8"))
                        if message.get("type") == "STATUS":
                            reply = {"node": self.node_id, "leader": self.leader,
                                     "electing": self.electing}
                            conn.sendall((json.dumps(reply) + "\n").encode("utf-8"))
                        else:
                            self.handle(message)
                    except (ValueError, OSError):
                        pass
                self.tick()
        finally:
            self.listener.close()

    def stop(self):
        """Stop the actual node thread. Its TCP listener closes on exit."""
        self.stop_event.set()


def query_status(address):
    """Read node state over TCP: the demo does not inspect node clock/state directly."""
    try:
        with socket.create_connection(address, timeout=0.25) as sock:
            sock.settimeout(0.25)
            sock.sendall(b'{"type":"STATUS"}\n')
            content = bytearray()
            while b"\n" not in content and len(content) < 4096:
                part = sock.recv(4096)
                if not part:
                    break
                content.extend(part)
        return json.loads(content.split(b"\n", 1)[0].decode("utf-8"))
    except (OSError, ValueError):
        return None
