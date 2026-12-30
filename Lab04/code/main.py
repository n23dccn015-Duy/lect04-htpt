"""One-click demonstration of Lecture 04's Bully election assignment."""
import multiprocessing as mp
import time

from election import ElectionNode, query_status


def run_node(node_id, control, console_lock):
    """Each process owns a TCP listener and an independent election thread."""
    def log(text):
        with console_lock:
            print(text, flush=True)

    with control:
        node = ElectionNode(node_id, log)
        control.send(node.address)
        try:
            addresses = control.recv()
        except EOFError:
            node.listener.close()
            return
        node.peers = {i: addr for i, addr in addresses.items() if i != node_id}
        node.last_heartbeat = time.monotonic()
        node.start()
        try:
            # The parent closes the control pipe to stop this node. All
            # heartbeats, election messages and status queries use TCP.
            control.recv()
        except EOFError:
            pass
        finally:
            node.stop()
            node.join(timeout=1.0)
            if node.is_alive():
                raise RuntimeError(f"P{node_id} thread did not stop")


def main():
    ctx = mp.get_context("spawn")
    console_lock = ctx.Lock()

    def log(text):
        with console_lock:
            print(text, flush=True)

    processes = {}
    controls = {}
    addresses = {}
    try:
        log("[SYSTEM] Start 5 processes P1..P5 with TCP sockets on localhost")
        for i in range(1, 6):
            parent, child = ctx.Pipe()
            proc = ctx.Process(target=run_node, args=(i, child, console_lock), name=f"P{i}")
            proc.start()
            child.close()
            processes[i] = proc
            controls[i] = parent
        for i, control in controls.items():
            if not control.poll(10):
                raise RuntimeError(f"P{i} did not start")
            addresses[i] = control.recv()
            log(f"[SYSTEM] P{i} PID={processes[i].pid} TCP port={addresses[i][1]}")
        for control in controls.values():
            control.send(addresses)
        if not all(query_status(addr) for addr in addresses.values()):
            raise RuntimeError("Not all nodes are reachable")
        log("[SYSTEM] Initial coordinator: P5")
        time.sleep(0.8)

        log("\n[SYSTEM] Inject crash: stopping active leader thread P5")
        controls[5].close()
        processes[5].join(timeout=3.0)
        if processes[5].exitcode != 0:
            raise RuntimeError("P5 did not stop cleanly")
        log("[SYSTEM] P5 process stopped; TCP listener closed")

        # Ask each surviving node its view over TCP, rather than sharing node state.
        deadline = time.monotonic() + 7.0
        statuses = {}
        while time.monotonic() < deadline:
            time.sleep(0.15)
            statuses = {i: query_status(addresses[i]) for i in range(1, 5)}
            if all(value and value["leader"] == 4 and not value["electing"]
                   for value in statuses.values()):
                break

        log("\n[SYSTEM] Coordinator status obtained over TCP:")
        for i in range(1, 5):
            status = statuses.get(i)
            log(f"[SYSTEM] P{i} -> leader " +
                (f"P{status['leader']}" if status else "unavailable"))
        if not all(value and value["leader"] == 4 and not value["electing"]
                   for value in statuses.values()):
            raise RuntimeError("Election not completed within demo window")
        log("[SYSTEM] DEMO COMPLETE: remaining nodes agree on new leader P4")
    finally:
        for control in controls.values():
            control.close()
        for proc in processes.values():
            proc.join(timeout=3.0)
            if proc.is_alive():
                proc.terminate()
                proc.join(timeout=2.0)
        log("[SYSTEM] All node processes stopped")


if __name__ == "__main__":
    main()
