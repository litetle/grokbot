#!/usr/bin/env python3
"""小黑球炮弹战 · 联机版

基于公开仓库 zwz-123a/grokbot-mini-games 的 ep35-tankshell（B 站 BV1zY19zJEbw）
改写：保留原版场地、弹道、墙面反弹和计分，补上人手操控和局域网两人对抗。

本目录是本地改造，不会向原仓库推送。
"""
from __future__ import annotations

import argparse
import math
import os
import random
import subprocess
import sys
import time

import pygame

from netplay import DEFAULT_PORT, NetClient, NetHost, guess_lan_ips, parse_addr

W, H = 1280, 720
FPS = 30
HUD_H = 70

# 场地边界（炮弹和坦克都不能出去）
ARENA = pygame.Rect(24, HUD_H + 14, W - 48, H - HUD_H - 30)

# 场内障碍：混凝土块（程序自绘）
BLOCKS = [
    pygame.Rect(610, 170, 60, 170),
    pygame.Rect(610, 480, 60, 170),
    pygame.Rect(320, 250, 150, 40),
    pygame.Rect(320, 540, 150, 40),
    pygame.Rect(810, 250, 150, 40),
    pygame.Rect(810, 540, 150, 40),
]

TANK_R = 28
TANK_SPEED = 2.3
BODY_TURN = 5.0
TURRET_TURN = 4.0
TURRET_TURN_MOUSE = 12.0
BARREL_LEN = 46

SHELL_R = 13
SHELL_SPEED = 10.0
SHELL_SUB = 2
MAX_BOUNCE = 3
SHELL_LIFE = 260

RELOAD = 48          # 开炮后到下一发装好的帧数
LOAD_ANIM = 16       # 装弹动画：小黑球从车尾滚进炮管
HIT_FLASH = 30
INVULN = 45
BANNER_FRAMES = 36

# 自动玩家瞄准误差（度）与 AI 对手瞄准误差（度）
PLAYER_AIM_ERR = 1.6
ENEMY_AIM_ERR = 4.5

TEAL = (40, 175, 175)
CORAL = (235, 112, 90)

DEFAULT_WIN_SCORE = 5


# ---------------------------------------------------------------------------
# 物理：与 original/tankshell.py 保持同一套
# ---------------------------------------------------------------------------

def load_fonts():
    for p in (
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ):
        if os.path.exists(p):
            return [pygame.font.Font(p, s) for s in (46, 26, 20, 15)]
    path = None
    for n in ("notosanscjksc", "notosanscjk", "wenquanyimicrohei", "wqymicrohei", "sourcehansanssc"):
        path = pygame.font.match_font(n)
        if path:
            break
    return [pygame.font.Font(path, s) for s in (46, 26, 20, 15)]


def draw_ball(surf, cx, cy, r, flash=False):
    """正脸两条粗竖条小黑球：每只眼一道粗竖白条，合起来像暂停键 ‖。"""
    cx, cy, r = int(cx), int(cy), int(r)
    body = (90, 40, 40) if flash else (16, 16, 20)
    pygame.draw.circle(surf, body, (cx, cy), r)
    pygame.draw.circle(surf, (70, 80, 110), (cx, cy), r, 2)
    pygame.draw.circle(surf, (50, 52, 62), (cx - r // 3, cy - r // 3), max(2, r // 5))
    bar_w = max(3, r // 5)
    bar_h = max(7, int(r * 0.72))
    off = max(3, r // 3)
    for ex in (cx - off, cx + off):
        y0 = cy - bar_h // 2
        pygame.draw.line(surf, (245, 245, 250), (ex, y0), (ex, y0 + bar_h), bar_w)


def angle_diff(a, b):
    """a→b 的最短角差（度，-180..180）。"""
    return (b - a + 180.0) % 360.0 - 180.0


def point_blocked(x, y, r):
    """圆心 (x,y) 半径 r 是否撞墙/出界。"""
    if x - r < ARENA.left or x + r > ARENA.right or y - r < ARENA.top or y + r > ARENA.bottom:
        return True
    for b in BLOCKS:
        px = min(max(x, b.left), b.right)
        py = min(max(y, b.top), b.bottom)
        if (x - px) ** 2 + (y - py) ** 2 < r * r:
            return True
    return False


def in_half(x, half, r=TANK_R):
    lo, hi = half
    return (x - r) >= lo and (x + r) <= hi


def shell_step(x, y, vx, vy):
    """炮弹走一个子步，按轴分开处理反弹。返回 (x, y, vx, vy, bounced)。"""
    bounced = False
    nx = x + vx
    if point_blocked(nx, y, SHELL_R):
        vx = -vx
        bounced = True
        nx = x
    ny = y + vy
    if point_blocked(nx, ny, SHELL_R):
        vy = -vy
        bounced = True
        ny = y
    return nx, ny, vx, vy, bounced


def simulate_shot(sx, sy, ang, target, shooter):
    """预演一发炮弹（和真实炮弹同一套物理）。
    target/shooter 为 (x, y, vx, vy)，目标按当前速度线性外推。
    返回 ("hit"|"self"|"none", 反弹次数, 帧数)。"""
    rad = math.radians(ang)
    vx = math.cos(rad) * SHELL_SPEED / SHELL_SUB
    vy = math.sin(rad) * SHELL_SPEED / SHELL_SUB
    x, y = sx, sy
    if point_blocked(x, y, SHELL_R):
        return "none", 0, 0
    bounces = 0
    for f in range(SHELL_LIFE):
        for _ in range(SHELL_SUB):
            x, y, vx, vy, b = shell_step(x, y, vx, vy)
            if b:
                bounces += 1
                if bounces > MAX_BOUNCE:
                    return "none", bounces, f
        tx = target[0] + target[2] * f
        ty = target[1] + target[3] * f
        if (x - tx) ** 2 + (y - ty) ** 2 < (TANK_R + SHELL_R - 4) ** 2:
            return "hit", bounces, f
        if bounces > 0 and (x - shooter[0]) ** 2 + (y - shooter[1]) ** 2 < (TANK_R + SHELL_R) ** 2:
            return "self", bounces, f
    return "none", bounces, SHELL_LIFE


def trace_shot(sx, sy, ang):
    """画出预演弹道用的点列 (x, y, bounces)。"""
    rad = math.radians(ang)
    vx = math.cos(rad) * SHELL_SPEED / SHELL_SUB
    vy = math.sin(rad) * SHELL_SPEED / SHELL_SUB
    x, y = sx, sy
    if point_blocked(x, y, SHELL_R):
        return []
    pts = [(x, y, 0)]
    bounces = 0
    for f in range(SHELL_LIFE):
        for _ in range(SHELL_SUB):
            x, y, vx, vy, b = shell_step(x, y, vx, vy)
            if b:
                bounces += 1
                if bounces > MAX_BOUNCE:
                    pts.append((x, y, bounces))
                    return pts
        pts.append((x, y, bounces))
    return pts


class Shell:
    def __init__(self, owner, x, y, ang, frame):
        self.owner = owner
        self.x, self.y = x, y
        rad = math.radians(ang)
        self.vx = math.cos(rad) * SHELL_SPEED / SHELL_SUB
        self.vy = math.sin(rad) * SHELL_SPEED / SHELL_SUB
        self.bounces = 0
        self.age = 0
        self.alive = True
        self.trail = []
        self.born = frame

    def to_dict(self):
        return {
            "x": self.x, "y": self.y, "vx": self.vx, "vy": self.vy,
            "bounces": self.bounces, "age": self.age, "alive": self.alive,
            "trail": [[round(px, 2), round(py, 2)] for px, py in self.trail],
            "born": self.born,
        }


class Tank:
    def __init__(self, name, label, color, x, y, body, half, rng, aim_mode):
        self.name = name
        self.label = label
        self.color = color
        self.x, self.y = float(x), float(y)
        self.vx = self.vy = 0.0
        self.body = body
        self.turret = body
        self.half = half
        self.rng = rng
        self.aim_mode = aim_mode
        self.waypoint = None
        self.reload = 30
        self.shell = None
        self.score = 0
        self.shots = 0
        self.hits = 0
        self.flash = 0
        self.invuln = 0
        self.plan = None       # (角度, 预计反弹数)
        self.wait = 0
        self.recoil = 0

    def muzzle(self):
        rad = math.radians(self.turret)
        return (self.x + math.cos(rad) * (BARREL_LEN + 2), self.y + math.sin(rad) * (BARREL_LEN + 2))

    def pick_waypoint(self):
        lo, hi = self.half
        for _ in range(40):
            x = self.rng.uniform(lo, hi)
            y = self.rng.uniform(ARENA.top + 50, ARENA.bottom - 50)
            if not point_blocked(x, y, TANK_R + 10):
                self.waypoint = (x, y)
                return
        self.waypoint = (self.x, self.y)

    def drive(self):
        if self.waypoint is None or math.hypot(self.waypoint[0] - self.x, self.waypoint[1] - self.y) < 12:
            self.pick_waypoint()
        wx, wy = self.waypoint
        want = math.degrees(math.atan2(wy - self.y, wx - self.x))
        d = angle_diff(self.body, want)
        self.body += max(-BODY_TURN, min(BODY_TURN, d))
        self.vx = self.vy = 0.0
        if abs(d) < 30:
            rad = math.radians(self.body)
            nx = self.x + math.cos(rad) * TANK_SPEED
            ny = self.y + math.sin(rad) * TANK_SPEED
            if point_blocked(nx, ny, TANK_R):
                self.pick_waypoint()
            else:
                self.vx, self.vy = nx - self.x, ny - self.y
                self.x, self.y = nx, ny

    def drive_human(self, inp):
        """人手：A/D 转车体，W/S 进退，受半场和墙限制。"""
        turn = int(inp.get("turn") or 0)
        throttle = int(inp.get("throttle") or 0)
        turn = max(-1, min(1, turn))
        throttle = max(-1, min(1, throttle))
        if turn:
            self.body = (self.body + turn * BODY_TURN) % 360.0
        self.vx = self.vy = 0.0
        if throttle:
            rad = math.radians(self.body)
            dx = math.cos(rad) * TANK_SPEED * throttle
            dy = math.sin(rad) * TANK_SPEED * throttle
            nx, ny = self.x + dx, self.y + dy
            if not point_blocked(nx, ny, TANK_R) and in_half(nx, self.half):
                self.vx, self.vy = dx, dy
                self.x, self.y = nx, ny
            elif not point_blocked(self.x + dx, self.y, TANK_R) and in_half(self.x + dx, self.half):
                self.vx, self.vy = dx, 0.0
                self.x = self.x + dx
            elif not point_blocked(self.x, self.y + dy, TANK_R) and in_half(self.x, self.half):
                self.vx, self.vy = 0.0, dy
                self.y = self.y + dy

    def aim_human(self, inp):
        if inp.get("aim") is not None:
            want = float(inp["aim"])
            d = angle_diff(self.turret, want)
            step = TURRET_TURN_MOUSE
            self.turret = (self.turret + max(-step, min(step, d))) % 360.0
        else:
            tturn = int(inp.get("turret") or 0)
            tturn = max(-1, min(1, tturn))
            if tturn:
                self.turret = (self.turret + tturn * TURRET_TURN) % 360.0

    def to_dict(self):
        return {
            "name": self.name,
            "label": self.label,
            "color": list(self.color),
            "x": self.x, "y": self.y, "vx": self.vx, "vy": self.vy,
            "body": self.body, "turret": self.turret,
            "reload": self.reload, "recoil": self.recoil,
            "flash": self.flash, "invuln": self.invuln,
            "score": self.score, "shots": self.shots, "hits": self.hits,
            "shell": self.shell.to_dict() if self.shell is not None else None,
        }

    def apply_dict(self, d):
        self.label = d.get("label", self.label)
        if "color" in d:
            self.color = tuple(d["color"])
        for k in ("x", "y", "vx", "vy", "body", "turret", "reload", "recoil",
                  "flash", "invuln", "score", "shots", "hits"):
            if k in d:
                setattr(self, k, d[k])
        sd = d.get("shell")
        if sd is None:
            self.shell = None
        else:
            sh = Shell(self, sd["x"], sd["y"], 0.0, sd.get("born", 0))
            sh.x, sh.y = sd["x"], sd["y"]
            sh.vx, sh.vy = sd.get("vx", 0.0), sd.get("vy", 0.0)
            sh.bounces = sd.get("bounces", 0)
            sh.age = sd.get("age", 0)
            sh.alive = sd.get("alive", True)
            sh.trail = [tuple(p) for p in sd.get("trail") or []]
            sh.born = sd.get("born", 0)
            self.shell = sh


class Game:
    def __init__(self, seed, modes=("bank", "direct"), labels=None, win_score=0):
        self.rng = random.Random(seed)
        self.seed = seed
        self.win_score = win_score
        labels = labels or ("我方·自动", "AI 对手")
        self.player = Tank("player", labels[0], TEAL, 150, 410, 0.0, (70, 560),
                           random.Random(seed * 7 + 1), modes[0])
        self.enemy = Tank("enemy", labels[1], CORAL, 1130, 410, 180.0, (720, 1210),
                          random.Random(seed * 7 + 2), modes[1])
        self.tanks = [self.player, self.enemy]
        self.frame = 0
        self.events = []
        self.sparks = []      # (x, y, 剩余帧, 颜色)
        self.banners = []     # (文字, 颜色, 剩余帧)
        self.total_bounce = 0
        self.status = "playing"  # playing / gameover
        self.winner = None      # "player" / "enemy" / None

    def log(self, kind, detail=""):
        self.events.append(f"{self.frame}:{kind}" + (f":{detail}" if detail else ""))

    def other(self, t):
        return self.enemy if t is self.player else self.player

    def plan_shot(self, t):
        o = self.other(t)
        mx, my = t.x, t.y
        target = (o.x, o.y, o.vx, o.vy)
        me = (t.x, t.y, 0.0, 0.0)
        if t.aim_mode == "bank":
            best = None
            a = 0.0
            while a < 360.0:
                rad = math.radians(a)
                sx = mx + math.cos(rad) * (BARREL_LEN + 2)
                sy = my + math.sin(rad) * (BARREL_LEN + 2)
                res, b, f = simulate_shot(sx, sy, a, target, me)
                if res == "hit":
                    key = (b, f)
                    if best is None or key < best[0]:
                        best = (key, a, b)
                a += 1.5
            if best is None:
                return None
            ang = best[1] + self.rng.gauss(0, PLAYER_AIM_ERR)
            return (ang % 360.0, best[2])
        # AI 对手：直接瞄人，带误差；预演一下，会弹回打到自己的角度就换一个
        dist = math.hypot(o.x - mx, o.y - my)
        lead = dist / SHELL_SPEED  # 按对手当前速度提前量
        base = math.degrees(math.atan2(o.y + o.vy * lead - my, o.x + o.vx * lead - mx))
        ang = base
        for _ in range(8):
            ang = base + self.rng.gauss(0, ENEMY_AIM_ERR)
            rad = math.radians(ang)
            sx = mx + math.cos(rad) * (BARREL_LEN + 2)
            sy = my + math.sin(rad) * (BARREL_LEN + 2)
            res, b, f = simulate_shot(sx, sy, ang, target, me)
            if res != "self":
                break
        return (ang % 360.0, 0)

    def fire(self, t):
        mx, my = t.muzzle()
        if point_blocked(mx, my, SHELL_R):
            t.plan = None
            return False
        t.shell = Shell(t, mx, my, t.turret, self.frame)
        t.shots += 1
        t.reload = RELOAD
        t.recoil = 6
        plan_b = t.plan[1] if t.plan else 0
        self.log("fire", f"{t.name}:ang={round(t.turret % 360, 1) % 360:.1f}:plan_bounce={plan_b}")
        t.plan = None
        return True

    def update(self, inputs=None):
        if self.status == "gameover":
            self.sparks = [(x, y, n - 1, c) for (x, y, n, c) in self.sparks if n > 1]
            self.banners = [(s, c, n - 1) for (s, c, n) in self.banners if n > 1]
            self.frame += 1
            return

        inputs = inputs or {}
        for t in self.tanks:
            if t.aim_mode == "human":
                inp = inputs.get(t.name) or {}
                t.drive_human(inp)
            else:
                t.drive()
            if t.flash:
                t.flash -= 1
            if t.invuln:
                t.invuln -= 1
            if t.recoil:
                t.recoil -= 1
            if t.reload > 0:
                t.reload -= 1
            o = self.other(t)
            if t.aim_mode == "human":
                inp = inputs.get(t.name) or {}
                t.aim_human(inp)
                if inp.get("fire") and t.shell is None and t.reload == 0:
                    self.fire(t)
                continue
            if t.shell is None and t.reload == 0:
                if t.plan is None:
                    t.plan = self.plan_shot(t)
                    if t.plan is None:
                        t.wait += 1
                        # 找不到路线：先把炮口朝向对手，过一会儿重新预演
                        want = math.degrees(math.atan2(o.y - t.y, o.x - t.x))
                        t.turret += max(-TURRET_TURN, min(TURRET_TURN, angle_diff(t.turret, want)))
                        t.reload = 6
                        continue
                d = angle_diff(t.turret, t.plan[0])
                t.turret += max(-TURRET_TURN, min(TURRET_TURN, d))
                if abs(d) <= TURRET_TURN:
                    t.turret = t.plan[0]
                    self.fire(t)
            else:
                if t.shell is None:
                    want = math.degrees(math.atan2(o.y - t.y, o.x - t.x))
                    t.turret += max(-2.0, min(2.0, angle_diff(t.turret, want)))
                # 炮塔转动时间较长时，计划可能过期：瞄准阶段每 20 帧重算一次
            if t.plan is not None and t.shell is None and t.reload == 0 and self.frame % 20 == 0:
                t.plan = None

        self.update_shells()

        self.sparks = [(x, y, n - 1, c) for (x, y, n, c) in self.sparks if n > 1]
        self.banners = [(s, c, n - 1) for (s, c, n) in self.banners if n > 1]

        if self.win_score > 0:
            if self.player.score >= self.win_score or self.enemy.score >= self.win_score:
                self.status = "gameover"
                if self.player.score > self.enemy.score:
                    self.winner = "player"
                elif self.enemy.score > self.player.score:
                    self.winner = "enemy"
                else:
                    self.winner = None
                label = {"player": self.player.label, "enemy": self.enemy.label}.get(self.winner, "平局")
                if self.winner:
                    self.banners.append((f"{label} 胜！", self.player.color if self.winner == "player" else self.enemy.color, 90))
                    self.log("win", self.winner)
                else:
                    self.banners.append(("平局", (240, 240, 240), 90))
                    self.log("win", "draw")

        self.frame += 1

    def update_shells(self):
        shells = [t.shell for t in self.tanks if t.shell is not None]
        for s in shells:
            for _ in range(SHELL_SUB):
                if not s.alive:
                    break
                s.x, s.y, s.vx, s.vy, b = shell_step(s.x, s.y, s.vx, s.vy)
                if b:
                    s.bounces += 1
                    self.total_bounce += 1
                    if s.bounces > MAX_BOUNCE:
                        s.alive = False
                        self.sparks.append((s.x, s.y, 14, (150, 150, 160)))
                        self.log("break", f"{s.owner.name}:bounces={MAX_BOUNCE}")
                    else:
                        self.sparks.append((s.x, s.y, 12, (255, 220, 120)))
                        self.log("bounce", f"{s.owner.name}:n={s.bounces}:x={s.x:.0f}:y={s.y:.0f}")
            if not s.alive:
                continue
            s.age += 1
            s.trail.append((s.x, s.y))
            s.trail = s.trail[-8:]
            for t in self.tanks:
                if t.invuln:
                    continue
                if t is s.owner and s.bounces == 0:
                    continue
                if (s.x - t.x) ** 2 + (s.y - t.y) ** 2 < (TANK_R + SHELL_R - 4) ** 2:
                    s.alive = False
                    t.flash = HIT_FLASH
                    t.invuln = INVULN
                    if t is s.owner:
                        o = self.other(t)
                        o.score += 1
                        self.banners.append(("误伤！", t.color, BANNER_FRAMES))
                        self.log("selfhit", f"{t.name}:bounces={s.bounces}")
                        self.log("score", f"{o.name}:{self.player.score}-{self.enemy.score}")
                    else:
                        s.owner.score += 1
                        s.owner.hits += 1
                        self.banners.append(("命中！", s.owner.color, BANNER_FRAMES))
                        self.log("hit", f"{s.owner.name}->{t.name}:bounces={s.bounces}")
                        self.log("score", f"{s.owner.name}:{self.player.score}-{self.enemy.score}")
                    self.sparks.append((s.x, s.y, 20, (255, 120, 80)))
                    break
            if s.alive and s.age > SHELL_LIFE:
                s.alive = False
                self.log("expire", s.owner.name)
        # 两发炮弹对撞
        live = [t.shell for t in self.tanks if t.shell is not None and t.shell.alive]
        if len(live) == 2:
            a, b = live
            if (a.x - b.x) ** 2 + (a.y - b.y) ** 2 < (SHELL_R + 2) ** 2:
                a.alive = b.alive = False
                self.sparks.append(((a.x + b.x) / 2, (a.y + b.y) / 2, 18, (255, 255, 255)))
                self.banners.append(("对撞！", (240, 240, 240), BANNER_FRAMES))
                self.log("clash")
        for t in self.tanks:
            if t.shell is not None and not t.shell.alive:
                t.shell = None

    def to_state(self, extra=None):
        st = {
            "type": "state",
            "frame": self.frame,
            "status": self.status,
            "winner": self.winner,
            "seed": self.seed,
            "win_score": self.win_score,
            "total_bounce": self.total_bounce,
            "player": self.player.to_dict(),
            "enemy": self.enemy.to_dict(),
            "sparks": [[x, y, n, list(c)] for (x, y, n, c) in self.sparks],
            "banners": [[s, list(c), n] for (s, c, n) in self.banners],
        }
        if extra:
            st.update(extra)
        return st

    def apply_state(self, st):
        self.frame = st.get("frame", self.frame)
        self.status = st.get("status", self.status)
        self.winner = st.get("winner")
        self.total_bounce = st.get("total_bounce", self.total_bounce)
        self.win_score = st.get("win_score", self.win_score)
        if "player" in st:
            self.player.apply_dict(st["player"])
        if "enemy" in st:
            self.enemy.apply_dict(st["enemy"])
        self.sparks = [(x, y, n, tuple(c)) for x, y, n, c in st.get("sparks") or []]
        self.banners = [(s, tuple(c), n) for s, c, n in st.get("banners") or []]


# ---------------------------------------------------------------------------
# 绘制（在原版基础上加瞄准线、预演、联机提示、胜负）
# ---------------------------------------------------------------------------

def draw_floor(surf):
    surf.fill((22, 26, 34))
    pygame.draw.rect(surf, (34, 40, 50), ARENA)
    for x in range(ARENA.left, ARENA.right, 40):
        pygame.draw.line(surf, (40, 47, 58), (x, ARENA.top), (x, ARENA.bottom))
    for y in range(ARENA.top, ARENA.bottom, 40):
        pygame.draw.line(surf, (40, 47, 58), (ARENA.left, y), (ARENA.right, y))
    pygame.draw.rect(surf, (120, 128, 140), ARENA, 4, border_radius=6)
    for y in range(ARENA.top + 10, ARENA.bottom, 28):
        pygame.draw.line(surf, (60, 68, 82), (W // 2, y), (W // 2, y + 14), 2)
    for b in BLOCKS:
        pygame.draw.rect(surf, (96, 102, 114), b, border_radius=6)
        pygame.draw.rect(surf, (140, 148, 160), b, 3, border_radius=6)
        inner = b.inflate(-14, -14)
        if inner.width > 0 and inner.height > 0:
            pygame.draw.rect(surf, (84, 90, 102), inner, border_radius=4)


def rot(px, py, ang):
    r = math.radians(ang)
    c, s = math.cos(r), math.sin(r)
    return px * c - py * s, px * s + py * c


def draw_tank(surf, t, frame):
    col = t.color
    if t.flash and (t.flash // 3) % 2 == 0:
        col = (255, 255, 255)
    dark = tuple(max(0, c - 70) for c in t.color)
    for side in (-1, 1):
        pts = [rot(px, py + side * 22, t.body) for px, py in ((-30, -7), (30, -7), (30, 7), (-30, 7))]
        pygame.draw.polygon(surf, (40, 42, 48), [(t.x + a, t.y + b) for a, b in pts])
        for k in range(-24, 30, 10):
            off = (k + int(frame * 1.5 if (t.vx or t.vy) else 0)) % 60 - 30
            a1 = rot(off, side * 22 - 6, t.body)
            a2 = rot(off, side * 22 + 6, t.body)
            pygame.draw.line(surf, (70, 72, 80), (t.x + a1[0], t.y + a1[1]), (t.x + a2[0], t.y + a2[1]), 2)
    pts = [rot(px, py, t.body) for px, py in ((-26, -16), (26, -16), (26, 16), (-26, 16))]
    pygame.draw.polygon(surf, col, [(t.x + a, t.y + b) for a, b in pts])
    pygame.draw.polygon(surf, dark, [(t.x + a, t.y + b) for a, b in pts], 3)
    rec = t.recoil
    rad = math.radians(t.turret)
    bx0, by0 = t.x + math.cos(rad) * 8, t.y + math.sin(rad) * 8
    blen = BARREL_LEN - rec
    bx1, by1 = t.x + math.cos(rad) * blen, t.y + math.sin(rad) * blen
    pygame.draw.line(surf, dark, (bx0, by0), (bx1, by1), 16)
    pygame.draw.line(surf, col, (bx0, by0), (bx1, by1), 10)
    pygame.draw.circle(surf, (20, 20, 24), (int(bx1), int(by1)), 6)
    if t.shell is None and 0 < t.reload <= LOAD_ANIM:
        p = 1.0 - t.reload / LOAD_ANIM
        d = -30 + p * (blen - 6 + 30)
        lx, ly = t.x + math.cos(rad) * d, t.y + math.sin(rad) * d
        draw_ball(surf, lx, ly, 10)
    pygame.draw.circle(surf, dark, (int(t.x), int(t.y)), 15)
    pygame.draw.circle(surf, col, (int(t.x), int(t.y)), 12)
    if t.shell is None and t.reload == 0:
        draw_ball(surf, bx1, by1, 9)


def draw_shell(surf, s):
    for i, (x, y) in enumerate(s.trail[:-1]):
        a = (i + 1) / max(1, len(s.trail))
        c = tuple(int(v * a) for v in s.owner.color)
        pygame.draw.circle(surf, c, (int(x), int(y)), max(2, int(SHELL_R * 0.45 * a)))
    draw_ball(surf, s.x, s.y, SHELL_R)


def draw_preview(surf, t):
    mx, my = t.muzzle()
    pts = trace_shot(mx, my, t.turret)
    if not pts:
        return
    step = 3
    for i in range(0, len(pts) - 1, step):
        x, y, b = pts[i]
        fade = 180 - min(140, b * 40)
        col = (80, 200, 160) if b == 0 else (240, 200, 80)
        pygame.draw.circle(surf, col, (int(x), int(y)), 2)
        # silence unused
        del fade


def draw_hud(surf, g, fonts, hint="", net_line=""):
    big, mid, small, tiny = fonts
    pygame.draw.rect(surf, (14, 16, 22), (0, 0, W, HUD_H))
    pygame.draw.line(surf, (60, 66, 80), (0, HUD_H), (W, HUD_H), 2)
    p, e = g.player, g.enemy
    t = surf.blit
    t(mid.render(f"{p.label}", True, TEAL), (24, 6))
    t(small.render(f"开炮 {p.shots}  命中 {p.hits}", True, (200, 210, 220)), (24, 40))
    sc = big.render(f"{p.score} : {e.score}", True, (250, 250, 250))
    t(sc, (W // 2 - sc.get_width() // 2, 4))
    lab = tiny.render("小黑球炮弹战", True, (170, 176, 190))
    t(lab, (W // 2 - 200 - lab.get_width() // 2, 12))
    tm = tiny.render(f"用时 {(g.frame + 1) / FPS:.1f}秒", True, (170, 176, 190))
    t(tm, (W // 2 + 200 - tm.get_width() // 2, 12))
    bc = tiny.render(f"反弹 {g.total_bounce} 次", True, (255, 220, 120))
    t(bc, (W // 2 + 200 - bc.get_width() // 2, 38))
    if g.win_score > 0:
        rule = tiny.render(f"先到 {g.win_score} 分", True, (130, 136, 150))
    else:
        rule = tiny.render("最多弹3次", True, (130, 136, 150))
    t(rule, (W // 2 - 200 - rule.get_width() // 2, 38))
    el = mid.render(f"{e.label}", True, CORAL)
    t(el, (W - 24 - el.get_width(), 6))
    es = small.render(f"开炮 {e.shots}  命中 {e.hits}", True, (200, 210, 220))
    t(es, (W - 24 - es.get_width(), 40))
    # 底栏
    pygame.draw.rect(surf, (14, 16, 22), (0, 690, W, 30))
    if hint:
        t(tiny.render(hint, True, (150, 156, 170)), (24, 696))
    if net_line:
        img = tiny.render(net_line, True, (140, 200, 200))
        t(img, (W - 24 - img.get_width(), 696))


def draw(surf, g, fonts, hint="", net_line="", preview_tank=None):
    draw_floor(surf)
    if preview_tank is not None:
        draw_preview(surf, preview_tank)
    for (x, y, n, c) in g.sparks:
        rr = int(6 + (20 - n) * 1.6)
        pygame.draw.circle(surf, c, (int(x), int(y)), rr, 3)
    for t in g.tanks:
        draw_tank(surf, t, g.frame)
    for t in g.tanks:
        if t.shell is not None:
            draw_shell(surf, t.shell)
    draw_hud(surf, g, fonts, hint=hint, net_line=net_line)
    big = fonts[0]
    mid = fonts[1]
    for i, (s, c, n) in enumerate(g.banners[-2:]):
        img = big.render(s, True, c)
        bg = pygame.Rect(0, 0, img.get_width() + 40, img.get_height() + 12)
        bg.center = (W // 2, 150 + i * 70)
        pygame.draw.rect(surf, (10, 12, 18), bg, border_radius=12)
        pygame.draw.rect(surf, c, bg, 3, border_radius=12)
        surf.blit(img, img.get_rect(center=bg.center))
    if g.status == "gameover":
        msg = mid.render("按 R 再来一局    Esc 离开", True, (220, 220, 230))
        surf.blit(msg, msg.get_rect(center=(W // 2, 280)))


def collect_local_input(me: Tank, fire_edge: bool, preview: bool) -> dict:
    keys = pygame.key.get_pressed()
    turn = 0
    throttle = 0
    turret = 0
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        turn -= 1
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        turn += 1
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        throttle += 1
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        throttle -= 1
    if keys[pygame.K_q]:
        turret -= 1
    if keys[pygame.K_e]:
        turret += 1
    aim = None
    mx, my = pygame.mouse.get_pos()
    # 鼠标在场地内才跟瞄，避免点到底栏时炮口乱转
    if ARENA.collidepoint(mx, my):
        aim = math.degrees(math.atan2(my - me.y, mx - me.x))
    return {
        "turn": turn,
        "throttle": throttle,
        "turret": turret,
        "aim": aim,
        "fire": bool(fire_edge),
        "preview": bool(preview),
    }


def simple_bot_input(me: Tank, other: Tank, frame: int) -> dict:
    """测试用简易机器人：车体大致朝向对手，炮口带提前量，装好就开。"""
    want = math.degrees(math.atan2(other.y - me.y, other.x - me.x))
    body_d = angle_diff(me.body, want)
    turn = 0 if abs(body_d) < 4 else (1 if body_d > 0 else -1)
    throttle = 1 if abs(body_d) < 40 else 0
    # 偶尔上下游走，避免一直顶墙
    if (frame // 45) % 2 == 0:
        throttle = 1
    dist = math.hypot(other.x - me.x, other.y - me.y)
    lead = dist / SHELL_SPEED
    aim = math.degrees(math.atan2(other.y + other.vy * lead - me.y,
                                  other.x + other.vx * lead - me.x))
    fire = me.shell is None and me.reload == 0 and abs(angle_diff(me.turret, aim)) < 8
    return {
        "turn": turn,
        "throttle": throttle,
        "turret": 0,
        "aim": aim,
        "fire": fire,
        "preview": False,
    }


def print_summary(g: Game):
    p, e = g.player, g.enemy
    print(
        f"score={p.score}-{e.score} player_shots={p.shots} player_hits={p.hits} "
        f"enemy_shots={e.shots} enemy_hits={e.hits} bounces={g.total_bounce} "
        f"time={g.frame / FPS:.2f}s frames={g.frame} seed={g.seed} status={g.status}",
        flush=True,
    )
    print("events=" + ",".join(g.events), flush=True)


def new_game(mode: str, seed: int, win_score: int) -> Game:
    if mode == "demo":
        return Game(seed, modes=("bank", "direct"),
                    labels=("我方·自动", "AI 对手"), win_score=0)
    if mode == "solo":
        return Game(seed, modes=("human", "direct"),
                    labels=("我方", "AI 对手"), win_score=win_score)
    if mode == "host":
        return Game(seed, modes=("human", "human"),
                    labels=("主机·青", "加入·珊瑚"), win_score=win_score)
    if mode == "join":
        return Game(seed, modes=("human", "human"),
                    labels=("主机·青", "加入·珊瑚"), win_score=win_score)
    raise ValueError(mode)


# ---------------------------------------------------------------------------
# 界面：菜单、等待、对局
# ---------------------------------------------------------------------------

HINT_SOLO = "WASD/方向键移动  鼠标瞄准  Q/E转炮  空格或左键开炮  按住Shift预演弹道  Esc离开"
HINT_DEMO = "自动玩家 vs AI（原版演示）  Esc离开"
HINT_HOST = "你是左边青色坦克。WASD移动  鼠标瞄准  空格/左键开炮  Shift预演  R再来  Esc离开"
HINT_JOIN = "你是右边珊瑚色坦克。WASD移动  鼠标瞄准  空格/左键开炮  Shift预演  R再来  Esc离开"


def blit_center(surf, font, text, y, color=(230, 230, 236)):
    img = font.render(text, True, color)
    surf.blit(img, img.get_rect(center=(W // 2, y)))


def run_menu(screen, fonts, clock, headless=False):
    """无参数启动时的选单。返回 ('demo'|'solo'|'host'|('join', addr)|None)。"""
    if headless:
        return "demo"
    selected = 0
    items = [
        ("1  单机：自己开炮，对阵 AI", "solo"),
        ("2  单机演示：自动玩家 vs AI（原版玩法）", "demo"),
        ("3  建立主机，等朋友加入", "host"),
        ("4  加入主机（输入 IP）", "join"),
    ]
    typing = False
    buf = "127.0.0.1"
    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return None
            if ev.type == pygame.KEYDOWN:
                if typing:
                    if ev.key == pygame.K_RETURN:
                        return ("join", buf.strip() or "127.0.0.1")
                    if ev.key == pygame.K_ESCAPE:
                        typing = False
                    elif ev.key == pygame.K_BACKSPACE:
                        buf = buf[:-1]
                    else:
                        ch = ev.unicode
                        if ch and ch.isprintable() and len(buf) < 40:
                            buf += ch
                    continue
                if ev.key in (pygame.K_ESCAPE,):
                    return None
                if ev.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % 4
                if ev.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % 4
                if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                    kind = items[selected][1]
                    if kind == "join":
                        typing = True
                    else:
                        return kind
                if ev.key == pygame.K_1:
                    return "solo"
                if ev.key == pygame.K_2:
                    return "demo"
                if ev.key == pygame.K_3:
                    return "host"
                if ev.key == pygame.K_4:
                    typing = True
                    selected = 3
        screen.fill((22, 26, 34))
        big, mid, small, tiny = fonts
        blit_center(screen, big, "小黑球炮弹战 · 联机版", 160, TEAL)
        blit_center(screen, small, "基于第35期公开源码的本地改造，可单机也可两人对打", 215, (170, 176, 190))
        for i, (label, _) in enumerate(items):
            col = (250, 250, 250) if i == selected else (160, 166, 180)
            prefix = "▶  " if i == selected else "    "
            blit_center(screen, mid, prefix + label, 300 + i * 52, col)
        if typing:
            blit_center(screen, small, "输入主机 IP（可写 IP:端口），回车加入，Esc 取消", 530, (200, 210, 160))
            blit_center(screen, mid, buf + "_", 575, (250, 250, 180))
        else:
            blit_center(screen, tiny, HINT_SOLO, 560, (130, 136, 150))
            blit_center(screen, tiny, "炮弹碰墙最多弹 3 次；先到 5 分获胜。两边都只能在自己半场移动。", 590, (130, 136, 150))
        pygame.display.flip()
        clock.tick(FPS)


def overlay_message(screen, fonts, title, lines):
    big, mid, small, tiny = fonts
    screen.fill((22, 26, 34))
    blit_center(screen, big, title, 240, TEAL)
    y = 320
    for line in lines:
        blit_center(screen, mid, line, y, (220, 220, 230))
        y += 42
    blit_center(screen, tiny, "Esc 取消", 620, (140, 146, 160))
    pygame.display.flip()


def init_display(caption, headless):
    if headless:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    pygame.font.init()
    flags = 0
    screen = pygame.display.set_mode((W, H), flags)
    pygame.display.set_caption(caption)
    fonts = load_fonts()
    clock = pygame.time.Clock()
    return screen, fonts, clock


def maybe_record_frame(screen, args, frame):
    if args.record:
        pygame.image.save(screen, os.path.join(args.record, f"f{frame:05d}.png"))
    for item in getattr(args, "_saves", {}):
        pass
    if frame in getattr(args, "_saves", {}):
        pygame.image.save(screen, args._saves[frame])


def maybe_make_mp4(args):
    if args.record and args.auto_mp4:
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                "-i", os.path.join(args.record, "f%05d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", args.auto_mp4,
            ],
            check=True,
        )
        print("mp4:", args.auto_mp4, flush=True)


def pump_quit():
    quit_requested = False
    fire_edge = False
    restart = False
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            quit_requested = True
        elif ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                quit_requested = True
            if ev.key in (pygame.K_SPACE,):
                fire_edge = True
            if ev.key == pygame.K_r:
                restart = True
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            fire_edge = True
    return quit_requested, fire_edge, restart


def run_demo_or_solo(mode, args, screen, fonts, clock):
    g = new_game(mode, args.seed, args.win_score)
    total = int(args.seconds * FPS) if args.seconds > 0 else None
    hint = HINT_DEMO if mode == "demo" else HINT_SOLO
    while True:
        quit_requested, fire_edge, restart = pump_quit()
        if quit_requested:
            break
        if g.status == "gameover" and restart:
            args.seed += 1
            g = new_game(mode, args.seed, args.win_score)
            continue
        cur = g.frame
        if mode == "solo":
            preview = pygame.key.get_pressed()[pygame.K_LSHIFT] or pygame.key.get_pressed()[pygame.K_RSHIFT]
            inp = collect_local_input(g.player, fire_edge, preview)
            if args.bot:
                inp = simple_bot_input(g.player, g.enemy, g.frame)
                preview = False
            g.update({"player": inp})
            preview_tank = g.player if (inp.get("preview") and g.player.shell is None) else None
        else:
            g.update()
            preview_tank = None
        g.frame = cur
        draw(screen, g, fonts, hint=hint, preview_tank=preview_tank)
        maybe_record_frame(screen, args, cur)
        g.frame = cur + 1
        if not args.record:
            pygame.display.flip()
            if os.environ.get("SDL_VIDEODRIVER") != "dummy":
                clock.tick(FPS)
        if total is not None and g.frame >= total:
            break
        if args.headless and mode == "solo" and g.status == "gameover":
            break
    print_summary(g)
    maybe_make_mp4(args)
    return 0


def run_host(args, screen, fonts, clock):
    seed = args.seed
    host = NetHost(port=args.port, win_score=args.win_score, seed=seed)
    try:
        host.start()
    except OSError as e:
        print(f"无法监听端口 {args.port}: {e}", flush=True)
        if not args.headless:
            overlay_message(screen, fonts, "无法建立主机", [str(e), "换一个端口试试"])
            pygame.time.wait(1200)
        return 1
    ips = guess_lan_ips()
    ip_text = "  或  ".join(ips)
    print(f"host listening port={args.port} ips={ips}", flush=True)

    # 等待加入
    joined = False
    t0 = time.time()
    while not joined:
        if host.try_accept():
            joined = True
            break
        if args.headless and args.seconds > 0 and (time.time() - t0) > max(args.seconds, 8):
            print("host wait timeout", flush=True)
            host.close()
            return 2
        quit_requested, _, _ = pump_quit()
        if quit_requested:
            host.close()
            return 0
        if not args.headless:
            lines = [
                f"端口 {args.port}",
                f"本机地址：{ip_text}",
                "把上面的 IP 告诉对方，对方运行：",
                f"python tankshell.py --join {ips[0]}:{args.port}",
            ]
            if host.error:
                lines.append(host.error)
            overlay_message(screen, fonts, "等待对手加入…", lines)
            clock.tick(FPS)

    print(f"peer joined {host.peer_addr}", flush=True)
    g = new_game("host", seed, args.win_score)
    total = int(args.seconds * FPS) if args.seconds > 0 else None
    last_input = {}
    lag_ms = 0

    while True:
        quit_requested, fire_edge, restart = pump_quit()
        if quit_requested:
            break
        if host.disconnected:
            print("peer disconnected", flush=True)
            if args.headless:
                break
            overlay_message(screen, fonts, "对方已断开", ["窗口将返回，或按 Esc 离开"])
            # 再画一会儿，然后退出到调用方
            deadline = time.time() + 2.5
            while time.time() < deadline:
                q, _, _ = pump_quit()
                if q:
                    break
                clock.tick(FPS)
            break

        if g.status == "gameover" and (restart or host.restart_requested):
            host.restart_requested = False
            seed += 1
            args.seed = seed
            g = new_game("host", seed, args.win_score)
            print(f"rematch seed={seed}", flush=True)

        remote = host.pop_input() or {}
        if remote.get("t_sent"):
            # 粗略 RTT：若对方带了发送时间（本机时钟不可比），忽略；用 state 回显
            pass
        now = time.time()
        if args.bot:
            local = simple_bot_input(g.player, g.enemy, g.frame)
        else:
            preview = False
            if not args.headless:
                keys = pygame.key.get_pressed()
                preview = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
            local = collect_local_input(g.player, fire_edge, preview)
        last_input = local
        remote_inp = {
            "turn": remote.get("turn", 0),
            "throttle": remote.get("throttle", 0),
            "turret": remote.get("turret", 0),
            "aim": remote.get("aim"),
            "fire": bool(remote.get("fire")),
        }
        cur = g.frame
        if g.status != "gameover":
            g.update({"player": local, "enemy": remote_inp})
        else:
            g.update()
        # 回显对方时间戳，便于加入方算延迟
        extra = {}
        if "t_sent" in remote:
            extra["t_echo"] = remote["t_sent"]
        extra["host_time"] = now
        ok = host.send_state(g.to_state(extra))
        if not ok:
            print("send state failed", flush=True)
            break
        if not args.headless:
            g.frame = cur
            preview_tank = g.player if local.get("preview") and g.player.shell is None else None
            net = f"已连接  {host.peer_addr[0]}"
            draw(screen, g, fonts, hint=HINT_HOST, net_line=net, preview_tank=preview_tank)
            maybe_record_frame(screen, args, cur)
            g.frame = cur + 1
            if not args.record:
                pygame.display.flip()
                if os.environ.get("SDL_VIDEODRIVER") != "dummy":
                    clock.tick(FPS)
        else:
            if os.environ.get("SDL_VIDEODRIVER") != "dummy":
                clock.tick(FPS)
        if total is not None and g.frame >= total:
            break

    print_summary(g)
    maybe_make_mp4(args)
    host.close()
    return 0


def run_join(args, screen, fonts, clock, addr_spec):
    try:
        host, port = parse_addr(addr_spec, args.port)
    except ValueError as e:
        print(f"地址无效: {e}", flush=True)
        return 1
    client = NetClient()
    print(f"joining {host}:{port}", flush=True)
    if not args.headless:
        overlay_message(screen, fonts, "正在加入…", [f"{host}:{port}"])
    try:
        welcome = client.connect(host, port)
    except ConnectionError as e:
        print(f"join failed: {e}", flush=True)
        if not args.headless:
            overlay_message(screen, fonts, "加入失败", [str(e)])
            pygame.time.wait(1500)
        return 1
    print(f"joined welcome={welcome}", flush=True)
    seed = int(welcome.get("seed", args.seed))
    win_score = int(welcome.get("win_score", args.win_score))
    g = new_game("join", seed, win_score)
    total = int(args.seconds * FPS) if args.seconds > 0 else None
    start_frames = 0
    lag_ms = None
    t0 = time.time()

    while True:
        quit_requested, fire_edge, restart = pump_quit()
        if quit_requested:
            break
        if client.disconnected:
            print("host disconnected", flush=True)
            if args.headless:
                break
            overlay_message(screen, fonts, "主机已断开", ["按 Esc 离开"])
            deadline = time.time() + 2.5
            while time.time() < deadline:
                q, _, _ = pump_quit()
                if q:
                    break
                clock.tick(FPS)
            break

        st = client.peek_state()
        if st:
            g.apply_state(st)
            if st.get("t_echo"):
                lag_ms = max(0.0, (time.time() - float(st["t_echo"])) * 1000.0)
            start_frames += 1

        if restart and g.status == "gameover":
            client.send_restart()

        if args.bot:
            inp = simple_bot_input(g.enemy, g.player, g.frame)
        elif args.headless:
            inp = {"turn": 0, "throttle": 0, "turret": 0, "aim": None, "fire": False}
        else:
            keys = pygame.key.get_pressed()
            preview = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
            inp = collect_local_input(g.enemy, fire_edge, preview)
        inp["t_sent"] = time.time()
        if not client.send_input(inp):
            print("send input failed", flush=True)
            break

        if not args.headless:
            preview_tank = None
            if not args.bot and inp.get("preview") and g.enemy.shell is None:
                preview_tank = g.enemy
            net = "已连接主机"
            if lag_ms is not None:
                net = f"已连接  延迟约 {lag_ms:.0f} ms"
            draw(screen, g, fonts, hint=HINT_JOIN, net_line=net, preview_tank=preview_tank)
            maybe_record_frame(screen, args, g.frame)
            pygame.display.flip()
            if os.environ.get("SDL_VIDEODRIVER") != "dummy":
                clock.tick(FPS)
        else:
            if os.environ.get("SDL_VIDEODRIVER") != "dummy":
                clock.tick(FPS)
            elif st is None:
                time.sleep(0.005)

        if total is not None and (start_frames >= total or (time.time() - t0) > args.seconds + 5):
            break

    print_summary(g)
    maybe_make_mp4(args)
    client.close()
    return 0


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="小黑球炮弹战 · 联机版")
    ap.add_argument("--demo", action="store_true", help="自动玩家对战 AI 坦克（原版演示）")
    ap.add_argument("--solo", action="store_true", help="自己操控左边坦克，对阵 AI")
    ap.add_argument("--host", action="store_true", help="作为主机等待一名玩家加入")
    ap.add_argument("--join", metavar="HOST[:PORT]", help="加入主机，例如 192.168.1.8 或 192.168.1.8:7777")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"主机端口（默认 {DEFAULT_PORT}）")
    ap.add_argument("--win-score", type=int, default=DEFAULT_WIN_SCORE, help="先到几分获胜（默认 5；演示模式忽略）")
    ap.add_argument("--bot", action="store_true", help="用简易机器人代替键鼠（测试用）")
    ap.add_argument("--headless", action="store_true", help="无窗口（SDL dummy），用于协议测试")
    ap.add_argument("--record", help="录帧目录")
    ap.add_argument("--seconds", type=float, default=0, help="运行秒数，0 表示一直玩到退出；演示默认 20")
    ap.add_argument("--auto-mp4", help="录完用 ffmpeg 合成 mp4")
    ap.add_argument("--seed", type=int, default=35)
    ap.add_argument("--save-frame", action="append", default=[], help="帧号:文件.png")
    args = ap.parse_args(argv)
    # 原版 --demo 不写 --seconds 时跑 20 秒，保持兼容
    if args.demo and args.seconds == 0 and not args.host and not args.join:
        args.seconds = 20
    return args


def main(argv=None):
    args = parse_args(argv)
    if args.headless:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    if args.record:
        os.makedirs(args.record, exist_ok=True)
    saves = {}
    for item in args.save_frame:
        n, path = item.split(":", 1)
        saves[int(n)] = path
    args._saves = saves

    modes = [args.demo, args.solo, args.host, bool(args.join)]
    if sum(1 for m in modes if m) > 1:
        print("请只选 --demo / --solo / --host / --join 之一", file=sys.stderr)
        return 2

    caption = "小黑球炮弹战 · 联机版"
    screen, fonts, clock = init_display(caption, args.headless)

    try:
        if args.demo:
            return run_demo_or_solo("demo", args, screen, fonts, clock)
        if args.solo:
            return run_demo_or_solo("solo", args, screen, fonts, clock)
        if args.host:
            return run_host(args, screen, fonts, clock)
        if args.join:
            return run_join(args, screen, fonts, clock, args.join)

        # 无参数：菜单（无窗口时退回演示）
        if args.headless:
            args.demo = True
            if args.seconds == 0:
                args.seconds = 20
            return run_demo_or_solo("demo", args, screen, fonts, clock)
        choice = run_menu(screen, fonts, clock)
        if choice is None:
            return 0
        if choice == "solo":
            return run_demo_or_solo("solo", args, screen, fonts, clock)
        if choice == "demo":
            if args.seconds == 0:
                args.seconds = 20
            return run_demo_or_solo("demo", args, screen, fonts, clock)
        if choice == "host":
            return run_host(args, screen, fonts, clock)
        if isinstance(choice, tuple) and choice[0] == "join":
            return run_join(args, screen, fonts, clock, choice[1])
        return 0
    finally:
        pygame.quit()


if __name__ == "__main__":
    sys.exit(main() or 0)
