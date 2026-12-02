"""局域网 TCP 联机：主机权威模拟，加入方只发送操作、接收并绘制状态。

协议：
  连接后先做握手（JSON，带协议名），随后每条消息都是
  4 字节大端长度 + UTF-8 JSON。
  加入方 → 主机：hello / input / restart
  主机 → 加入方：welcome / state / error

断线：任一侧套接字关闭或发送失败，对端将 status 设为 disconnected。
主机是唯一的规则裁判（移动、开炮、弹道、反弹、命中、比分、胜负）。
"""

from __future__ import annotations

import json
import socket
import struct
import threading
import time

DEFAULT_PORT = 7777
PROTOCOL = "tankshell-online-v1"
MAX_MSG = 1_000_000


def pack_msg(obj: dict) -> bytes:
    data = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if len(data) > MAX_MSG:
        raise ValueError("message too large")
    return struct.pack("!I", len(data)) + data


def send_msg(sock: socket.socket, obj: dict) -> None:
    sock.sendall(pack_msg(obj))


def recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("connection closed")
        buf.extend(chunk)
    return bytes(buf)


def recv_msg(sock: socket.socket) -> dict:
    (length,) = struct.unpack("!I", recv_exact(sock, 4))
    if length <= 0 or length > MAX_MSG:
        raise ValueError(f"invalid message length: {length}")
    raw = recv_exact(sock, length)
    obj = json.loads(raw.decode("utf-8"))
    if not isinstance(obj, dict):
        raise ValueError("message must be a JSON object")
    return obj


def configure_socket(sock: socket.socket) -> None:
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)


def guess_lan_ips() -> list[str]:
    """猜本机局域网 IPv4，给主机等待画面用。"""
    ips: list[str] = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            if ip and not ip.startswith("127."):
                ips.append(ip)
        finally:
            s.close()
    except OSError:
        pass
    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = info[4][0]
            if ip not in ips and not ip.startswith("127."):
                ips.append(ip)
    except OSError:
        pass
    return ips or ["127.0.0.1"]


def parse_addr(spec: str, default_port: int = DEFAULT_PORT) -> tuple[str, int]:
    """解析 'host' 或 'host:port'。"""
    spec = (spec or "").strip()
    if not spec:
        raise ValueError("空地址")
    if ":" in spec:
        host, port_s = spec.rsplit(":", 1)
        host = host.strip() or "127.0.0.1"
        try:
            port = int(port_s)
        except ValueError as e:
            raise ValueError(f"端口不是数字: {port_s}") from e
    else:
        host, port = spec, default_port
    if not (1 <= port <= 65535):
        raise ValueError(f"端口超出范围: {port}")
    return host, port


class NetHost:
    """监听一个端口，只接受一名加入者。在后台线程里收操作。"""

    def __init__(self, port: int = DEFAULT_PORT, win_score: int = 5, seed: int = 35):
        self.port = port
        self.win_score = win_score
        self.seed = seed
        self.sock: socket.socket | None = None
        self.conn: socket.socket | None = None
        self.peer_addr: tuple[str, int] | None = None
        self.latest_input: dict | None = None
        self.input_lock = threading.Lock()
        self.connected = False
        self.disconnected = False
        self.error: str | None = None
        self._recv_thread: threading.Thread | None = None
        self._stop = threading.Event()
        self.restart_requested = False
        self.msgs_in = 0
        self.msgs_out = 0

    def start(self) -> None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("0.0.0.0", self.port))
        sock.listen(1)
        sock.settimeout(0.25)
        self.sock = sock

    def close(self) -> None:
        self._stop.set()
        for s in (self.conn, self.sock):
            if s is None:
                continue
            try:
                s.close()
            except OSError:
                pass
        self.conn = None
        self.sock = None
        self.connected = False

    def try_accept(self) -> bool:
        """非阻塞地试着接受一名加入者。成功返回 True。"""
        if self.connected or self.sock is None:
            return self.connected
        try:
            conn, addr = self.sock.accept()
        except socket.timeout:
            return False
        except OSError as e:
            self.error = f"监听失败: {e}"
            return False
        try:
            configure_socket(conn)
            conn.settimeout(8.0)
            msg = recv_msg(conn)
            if msg.get("type") != "hello" or msg.get("protocol") != PROTOCOL:
                send_msg(conn, {
                    "type": "error",
                    "reason": f"协议不匹配，需要 {PROTOCOL}",
                })
                conn.close()
                self.error = "有人连上了，但协议不匹配"
                return False
            send_msg(conn, {
                "type": "welcome",
                "protocol": PROTOCOL,
                "side": "enemy",
                "seed": self.seed,
                "win_score": self.win_score,
                "port": self.port,
            })
        except (OSError, ValueError, json.JSONDecodeError, ConnectionError) as e:
            try:
                conn.close()
            except OSError:
                pass
            self.error = f"握手失败: {e}"
            return False
        conn.settimeout(None)
        self.conn = conn
        self.peer_addr = addr
        self.connected = True
        self.disconnected = False
        self.error = None
        self._recv_thread = threading.Thread(target=self._recv_loop, daemon=True)
        self._recv_thread.start()
        return True

    def _recv_loop(self) -> None:
        conn = self.conn
        if conn is None:
            return
        try:
            while not self._stop.is_set():
                msg = recv_msg(conn)
                self.msgs_in += 1
                typ = msg.get("type")
                if typ == "input":
                    with self.input_lock:
                        self.latest_input = msg
                elif typ == "restart":
                    self.restart_requested = True
                elif typ == "bye":
                    break
        except (OSError, ValueError, json.JSONDecodeError, ConnectionError):
            pass
        finally:
            self.disconnected = True
            self.connected = False

    def pop_input(self) -> dict | None:
        with self.input_lock:
            return self.latest_input

    def send_state(self, state: dict) -> bool:
        conn = self.conn
        if conn is None:
            return False
        try:
            send_msg(conn, state)
            self.msgs_out += 1
            return True
        except OSError:
            self.disconnected = True
            self.connected = False
            return False


class NetClient:
    """连到主机，后台线程收状态，主线程发操作。"""

    def __init__(self) -> None:
        self.sock: socket.socket | None = None
        self.latest_state: dict | None = None
        self.state_lock = threading.Lock()
        self.connected = False
        self.disconnected = False
        self.error: str | None = None
        self.welcome: dict | None = None
        self._recv_thread: threading.Thread | None = None
        self._stop = threading.Event()
        self.msgs_in = 0
        self.msgs_out = 0
        self.last_state_at = 0.0

    def connect(self, host: str, port: int, timeout: float = 8.0) -> dict:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        try:
            sock.connect((host, port))
            configure_socket(sock)
            send_msg(sock, {"type": "hello", "protocol": PROTOCOL, "role": "client"})
            msg = recv_msg(sock)
        except (OSError, ValueError, json.JSONDecodeError, ConnectionError) as e:
            try:
                sock.close()
            except OSError:
                pass
            raise ConnectionError(f"无法加入 {host}:{port} — {e}") from e
        if msg.get("type") == "error":
            sock.close()
            raise ConnectionError(msg.get("reason") or "主机拒绝连接")
        if msg.get("type") != "welcome" or msg.get("protocol") != PROTOCOL:
            sock.close()
            raise ConnectionError("主机协议不匹配")
        sock.settimeout(None)
        self.sock = sock
        self.welcome = msg
        self.connected = True
        self.disconnected = False
        self.error = None
        self.last_state_at = time.time()
        self._recv_thread = threading.Thread(target=self._recv_loop, daemon=True)
        self._recv_thread.start()
        return msg

    def close(self) -> None:
        self._stop.set()
        sock = self.sock
        if sock is not None:
            try:
                send_msg(sock, {"type": "bye"})
            except OSError:
                pass
            try:
                sock.close()
            except OSError:
                pass
        self.sock = None
        self.connected = False

    def _recv_loop(self) -> None:
        sock = self.sock
        if sock is None:
            return
        try:
            while not self._stop.is_set():
                msg = recv_msg(sock)
                self.msgs_in += 1
                if msg.get("type") == "state":
                    with self.state_lock:
                        self.latest_state = msg
                    self.last_state_at = time.time()
                elif msg.get("type") == "error":
                    self.error = msg.get("reason") or "主机报错"
                    break
        except (OSError, ValueError, json.JSONDecodeError, ConnectionError):
            pass
        finally:
            self.disconnected = True
            self.connected = False

    def peek_state(self) -> dict | None:
        with self.state_lock:
            return self.latest_state

    def send_input(self, inp: dict) -> bool:
        sock = self.sock
        if sock is None:
            return False
        try:
            payload = {"type": "input", **inp}
            send_msg(sock, payload)
            self.msgs_out += 1
            return True
        except OSError:
            self.disconnected = True
            self.connected = False
            return False

    def send_restart(self) -> bool:
        sock = self.sock
        if sock is None:
            return False
        try:
            send_msg(sock, {"type": "restart"})
            self.msgs_out += 1
            return True
        except OSError:
            self.disconnected = True
            self.connected = False
            return False
