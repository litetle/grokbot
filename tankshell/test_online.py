#!/usr/bin/env python3
"""无窗口验证：原版物理是否保持，以及 127.0.0.1 两进程/两套接字能否对打。"""
from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
import traceback

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from netplay import DEFAULT_PORT, NetClient, NetHost, parse_addr
from tankshell import (
    ARENA,
    FPS,
    Game,
    SHELL_LIFE,
    TANK_R,
    in_half,
    new_game,
    point_blocked,
    simple_bot_input,
)

ROOT = os.path.dirname(os.path.abspath(__file__))
PY = os.path.join(ROOT, ".venv", "bin", "python")
if not os.path.exists(PY):
    PY = sys.executable
GAME = os.path.join(ROOT, "tankshell.py")
ORIG = os.path.join(ROOT, "original", "tankshell.py")

PASSED = []
FAILED = []


def check(name, cond, detail=""):
    if cond:
        PASSED.append(name)
        print(f"  PASS  {name}", flush=True)
    else:
        FAILED.append((name, detail))
        print(f"  FAIL  {name}  {detail}", flush=True)
    return cond


def test_parse_addr():
    print("== 地址解析", flush=True)
    check("host only", parse_addr("192.168.1.8") == ("192.168.1.8", DEFAULT_PORT))
    check("host:port", parse_addr("10.0.0.2:9000") == ("10.0.0.2", 9000))
    try:
        parse_addr("10.0.0.2:abc")
        check("bad port", False, "should raise")
    except ValueError:
        check("bad port", True)


def test_half_and_block():
    print("== 半场与墙", flush=True)
    check("left mid blocked for player half", not in_half(640, (70, 560)))
    check("player start in half", in_half(150, (70, 560)))
    check("enemy start in half", in_half(1130, (720, 1210)))
    check("center block blocks", point_blocked(640, 250, 13))
    check("corridor open", not point_blocked(640, 410, 13))
    check("arena left edge", point_blocked(ARENA.left, 410, 13))


def test_demo_physics_vs_original():
    print("== 演示模式与原版事件对照（seed=35, 8 秒）", flush=True)
    seconds = 8
    env = os.environ.copy()
    env["SDL_VIDEODRIVER"] = "dummy"
    # 原版默认 seconds=20，必须显式传入
    r1 = subprocess.run(
        [PY, ORIG, "--demo", "--seconds", str(seconds), "--seed", "35"],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=30,
    )
    r2 = subprocess.run(
        [PY, GAME, "--demo", "--seconds", str(seconds), "--seed", "35", "--headless"],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=30,
    )
    check("original exit 0", r1.returncode == 0, r1.stderr[-400:])
    check("ours exit 0", r2.returncode == 0, r2.stderr[-400:])
    def grab(out, key):
        for line in out.splitlines():
            if line.startswith(key):
                return line
        return ""
    o_score = grab(r1.stdout, "score=")
    n_score = grab(r2.stdout, "score=")
    o_ev = grab(r1.stdout, "events=")
    n_ev = grab(r2.stdout, "events=")
    check("score line present", bool(o_score) and bool(n_score), f"orig={o_score!r} ours={n_score!r}")
    # 我们的摘要多了 status= 字段，比较前缀
    if o_score and n_score:
        # original: score=... seed=35
        # ours:     score=... seed=35 status=playing
        check("score matches original", n_score.startswith(o_score), f"\n  orig {o_score}\n  ours {n_score}")
    check("events match original", o_ev == n_ev, f"\n  orig {o_ev[:200]}\n  ours {n_ev[:200]}")


def test_direct_hit():
    print("== 直线开炮命中", flush=True)
    g = new_game("host", 35, win_score=5)
    # 双方停在出生点，左边炮口朝右开火
    g.player.reload = 0
    g.update({"player": {"turn": 0, "throttle": 0, "turret": 0, "aim": 0.0, "fire": True},
              "enemy": {"turn": 0, "throttle": 0, "turret": 0, "aim": 180.0, "fire": False}})
    check("shell spawned", g.player.shell is not None)
    hit = False
    for _ in range(200):
        g.update({"player": {}, "enemy": {}})
        if any(e.startswith(str(g.frame - 1) + ":hit:") or ":hit:" in e for e in g.events[-6:]):
            hit = True
            break
        if g.player.score >= 1:
            hit = True
            break
    check("player scored a hit", g.player.score == 1 and g.enemy.score == 0,
          f"score={g.player.score}-{g.enemy.score} events={g.events}")
    check("hit event logged", any(":hit:player->enemy" in e for e in g.events), str(g.events))
    check("invuln applied", g.enemy.invuln > 0)


def test_clash():
    print("== 对射对撞", flush=True)
    g = new_game("host", 35, win_score=5)
    g.player.reload = 0
    g.enemy.reload = 0
    g.update({
        "player": {"aim": 0.0, "fire": True},
        "enemy": {"aim": 180.0, "fire": True},
    })
    check("both shells", g.player.shell is not None and g.enemy.shell is not None)
    for _ in range(200):
        g.update({"player": {}, "enemy": {}})
        if any(":clash" in e for e in g.events):
            break
    check("clash happened", any(e.endswith(":clash") or e.split(":")[1] == "clash" for e in g.events),
          str(g.events))
    check("no score on clash", g.player.score == 0 and g.enemy.score == 0,
          f"score={g.player.score}-{g.enemy.score}")


def test_bounce():
    print("== 墙面反弹（向上打顶墙）", flush=True)
    g = new_game("host", 35, win_score=5)
    g.player.reload = 0
    g.player.x, g.player.y = 200, 200
    g.player.turret = 270  # 向上
    g.update({"player": {"aim": 270.0, "fire": True}, "enemy": {}})
    bounced = False
    broke = False
    for _ in range(SHELL_LIFE + 10):
        g.update({"player": {}, "enemy": {}})
        if any(":bounce:player" in e for e in g.events):
            bounced = True
        if any(":break:player" in e for e in g.events):
            broke = True
            break
        if g.player.shell is None and bounced:
            break
    check("bounced at least once", bounced, str(g.events))
    check("total_bounce > 0", g.total_bounce > 0, str(g.total_bounce))


def test_selfhit():
    print("== 反弹误伤", flush=True)
    # 贴着右侧半场的墙，朝右打，反弹回来打到自己
    g = new_game("host", 1, win_score=5)
    g.enemy.reload = 0
    g.enemy.x, g.enemy.y = 1180, 410
    g.enemy.turret = 0  # 朝右打右墙
    g.player.y = 100  # 挪开以免被误打
    g.update({"player": {}, "enemy": {"aim": 0.0, "fire": True}})
    for _ in range(120):
        g.update({"player": {}, "enemy": {}})
        if any(":selfhit:" in e for e in g.events):
            break
    check("selfhit scored for the other", any(":selfhit:enemy" in e for e in g.events)
          and g.player.score == 1, str(g.events) + f" score={g.player.score}-{g.enemy.score}")


def test_win_and_freeze():
    print("== 先到 N 分冻结", flush=True)
    g = new_game("host", 35, win_score=2)
    g.player.score = 1
    g.player.reload = 0
    g.update({"player": {"aim": 0.0, "fire": True}, "enemy": {}})
    for _ in range(200):
        g.update({"player": {}, "enemy": {}})
        if g.status == "gameover":
            break
    check("gameover", g.status == "gameover" and g.winner == "player",
          f"status={g.status} winner={g.winner} score={g.player.score}-{g.enemy.score}")
    shots_before = g.player.shots
    g.player.reload = 0
    g.update({"player": {"aim": 0.0, "fire": True}, "enemy": {}})
    check("no fire after gameover", g.player.shots == shots_before and g.player.shell is None)


def test_human_stays_in_half():
    print("== 人手不能开出半场", flush=True)
    g = new_game("host", 35, win_score=5)
    g.player.x, g.player.y = 520, 410
    g.player.body = 0  # 朝右
    for _ in range(80):
        g.update({"player": {"throttle": 1, "turn": 0}, "enemy": {}})
    check("x stayed in left half", in_half(g.player.x, g.player.half), f"x={g.player.x}")
    check("did move right some", g.player.x > 520, f"x={g.player.x}")


def free_port() -> int:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def test_inprocess_net_duel():
    print("== 进程内主机+客户端：加入、开炮、状态同步、断线", flush=True)
    port = free_port()
    host = NetHost(port=port, win_score=5, seed=35)
    host.start()
    client = NetClient()
    # 等 accept
    joined = False
    err = None
    def do_connect():
        nonlocal err
        try:
            time.sleep(0.05)
            client.connect("127.0.0.1", port)
        except Exception as e:
            err = e
    import threading
    t = threading.Thread(target=do_connect)
    t.start()
    deadline = time.time() + 5
    while time.time() < deadline:
        if host.try_accept():
            joined = True
            break
        time.sleep(0.01)
    t.join(timeout=5)
    check("handshake ok", joined and client.connected and client.welcome
          and client.welcome.get("side") == "enemy" and err is None,
          f"joined={joined} welcome={client.welcome} err={err}")
    if not joined:
        host.close()
        client.close()
        return

    g = new_game("host", 35, win_score=5)
    # 加入方（右边）瞄准左边开火
    g.enemy.reload = 0
    # 先同步一帧空状态，再让客户端发开火
    host.send_state(g.to_state())
    # 等客户端线程收到
    time.sleep(0.05)
    st = client.peek_state()
    check("client got initial state", st is not None and st.get("frame") == g.frame,
          f"st={None if not st else st.get('frame')}")

    sent = client.send_input({"aim": 180.0, "fire": True, "turn": 0, "throttle": 0, "turret": 0,
                              "t_sent": time.time()})
    check("client send input", sent)
    # 等 recv 线程
    deadline = time.time() + 2
    remote = None
    while time.time() < deadline:
        remote = host.pop_input()
        if remote and remote.get("fire"):
            break
        time.sleep(0.01)
    check("host received fire", bool(remote and remote.get("fire")), f"remote={remote}")

    g.update({"player": {}, "enemy": {
        "aim": (remote or {}).get("aim", 180.0),
        "fire": True,
        "turn": 0, "throttle": 0,
    }})
    check("enemy shell on host", g.enemy.shell is not None)

    scored = False
    for _ in range(200):
        g.update({"player": {}, "enemy": {}})
        host.send_state(g.to_state())
        if g.enemy.score >= 1:
            scored = True
            break
    time.sleep(0.05)
    st = client.peek_state()
    check("host registered client hit", scored, f"score={g.player.score}-{g.enemy.score} ev={g.events}")
    check("client score matches host",
          st is not None and st["enemy"]["score"] == g.enemy.score and st["player"]["score"] == g.player.score,
          f"client={st['player']['score'] if st else None}:{st['enemy']['score'] if st else None} "
          f"host={g.player.score}-{g.enemy.score}")
    if st and g.enemy.shell is None:
        check("client saw shell disappear after hit", st["enemy"]["shell"] is None,
              f"shell={st['enemy']['shell']}")
    else:
        # 命中后壳已清空；若循环中途还有壳，以比分为准
        check("state frame advanced", st is not None and st["frame"] == g.frame,
              f"client frame={st.get('frame') if st else None} host={g.frame}")

    client.close()
    # 再让主机发一帧或等 recv 退出
    deadline = time.time() + 2
    while time.time() < deadline and not host.disconnected:
        host.send_state(g.to_state())
        time.sleep(0.05)
    check("host sees disconnect", host.disconnected, f"disconnected={host.disconnected}")
    host.close()


def test_two_processes():
    print("== 两个进程在 127.0.0.1 互连（简易机器人对打）", flush=True)
    port = free_port()
    env = os.environ.copy()
    env["SDL_VIDEODRIVER"] = "dummy"
    seconds = 6
    host_p = subprocess.Popen(
        [PY, GAME, "--host", "--port", str(port), "--headless", "--bot",
         "--seconds", str(seconds), "--seed", "35", "--win-score", "5"],
        cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    # 等端口就绪
    deadline = time.time() + 5
    ready = False
    while time.time() < deadline:
        s = socket.socket()
        try:
            s.settimeout(0.2)
            s.connect(("127.0.0.1", port))
            s.close()
            ready = True
            break
        except OSError:
            time.sleep(0.05)
        finally:
            try:
                s.close()
            except OSError:
                pass
    check("host port open", ready, "host did not listen in time")
    if not ready:
        host_p.kill()
        out, err = host_p.communicate(timeout=5)
        print("HOST OUT", out, "ERR", err, flush=True)
        return

    join_p = subprocess.Popen(
        [PY, GAME, "--join", f"127.0.0.1:{port}", "--headless", "--bot",
         "--seconds", str(seconds), "--seed", "35", "--win-score", "5"],
        cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    try:
        out_h, err_h = host_p.communicate(timeout=seconds + 15)
        out_j, err_j = join_p.communicate(timeout=15)
    except subprocess.TimeoutExpired:
        host_p.kill()
        join_p.kill()
        out_h, err_h = host_p.communicate()
        out_j, err_j = join_p.communicate()
        check("processes finished", False, "timeout")
        print("HOST OUT", out_h, "ERR", err_h, flush=True)
        print("JOIN OUT", out_j, "ERR", err_j, flush=True)
        return

    check("host process exit 0", host_p.returncode == 0, f"code={host_p.returncode} err={err_h[-400:]}")
    check("join process exit 0", join_p.returncode == 0, f"code={join_p.returncode} err={err_j[-400:]}")
    check("host accepted peer", "peer joined" in out_h, out_h[:400])
    check("client joined", "joined welcome=" in out_j, out_j[:400])

    def grab(out, key):
        for line in out.splitlines():
            if line.startswith(key):
                return line
        return ""

    hs = grab(out_h, "score=")
    js = grab(out_j, "score=")
    check("both printed score", bool(hs) and bool(js), f"host={hs} join={js}")

    def parse_score(line):
        # score=0-1 player_shots=... 
        try:
            part = line.split()[0]  # score=0-1
            a, b = part.split("=", 1)[1].split("-")
            # 后面字段
            def field(name):
                for tok in line.split():
                    if tok.startswith(name + "="):
                        return tok.split("=", 1)[1]
                return None
            return int(a), int(b), int(field("player_shots") or 0), int(field("enemy_shots") or 0), int(field("frames") or 0)
        except Exception as e:
            return None

    hp = parse_score(hs)
    jp = parse_score(js)
    check("score lines parse", hp is not None and jp is not None, f"h={hs} j={js}")
    if hp and jp:
        # 加入方最后一帧可能比主机少 1 帧，比分和开炮次数应一致（或最多差在最后一发未同步）
        check("scores equal", hp[0] == jp[0] and hp[1] == jp[1],
              f"host {hp} join {jp}\n  H {hs}\n  J {js}")
        check("shot counts close", abs(hp[2] - jp[2]) <= 1 and abs(hp[3] - jp[3]) <= 1,
              f"host shots {hp[2]}/{hp[3]} join {jp[2]}/{jp[3]}")
        check("ran multiple frames", hp[4] >= 30 and jp[4] >= 20, f"frames host={hp[4]} join={jp[4]}")
        check("someone fired", hp[2] + hp[3] > 0, f"shots={hp[2]}+{hp[3]}")
    if err_h.strip():
        print("  host stderr:", err_h[:400], flush=True)
    if err_j.strip():
        print("  join stderr:", err_j[:400], flush=True)


def main():
    pygame.init()
    tests = [
        test_parse_addr,
        test_half_and_block,
        test_demo_physics_vs_original,
        test_direct_hit,
        test_clash,
        test_bounce,
        test_selfhit,
        test_win_and_freeze,
        test_human_stays_in_half,
        test_inprocess_net_duel,
        test_two_processes,
    ]
    for fn in tests:
        try:
            fn()
        except Exception:
            name = fn.__name__
            FAILED.append((name, traceback.format_exc()))
            print(f"  ERROR {name}\n{traceback.format_exc()}", flush=True)
    print(flush=True)
    print(f"结果：{len(PASSED)} 通过，{len(FAILED)} 失败", flush=True)
    for name, detail in FAILED:
        print(f"  - {name}: {detail[:300]}", flush=True)
    pygame.quit()
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
