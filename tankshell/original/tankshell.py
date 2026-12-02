"""小黑球炮弹战 · Grok日记本 第35期「亲测小功能㉔」
原创俯视坦克对战小游戏（Python + pygame）：
小黑球（正脸两条粗竖条眼）被装进炮管，当炮弹打出去。
左边青色坦克是自动玩家：每次开炮前用同一套物理预演一圈角度，
挑一条能打中对面（可以借墙反弹）的路线；右边珊瑚色坦克是 AI 对手，直接瞄人、带误差。
炮弹碰墙会反弹，最多弹 3 次，第 4 次碰墙就碎掉；打中坦克计分。
"""
import argparse
import math
import os
import random
import subprocess
import sys

import pygame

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
    """正脸两条粗竖条小黑球：每只眼一道粗竖白条，合起来像暂停键 ‖（不是等于号横条，也不是斜眼）。"""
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


def shell_step(x, y, vx, vy):
    """炮弹走一个子步，按轴分开处理反弹。返回 (x, y, vx, vy, bounced, bx, by)。"""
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


class Game:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.seed = seed
        self.player = Tank("player", "我方·自动", TEAL, 150, 410, 0.0, (70, 560), random.Random(seed * 7 + 1), "bank")
        self.enemy = Tank("enemy", "AI 对手", CORAL, 1130, 410, 180.0, (720, 1210), random.Random(seed * 7 + 2), "direct")
        self.tanks = [self.player, self.enemy]
        self.frame = 0
        self.events = []
        self.sparks = []      # (x, y, 剩余帧, 颜色)
        self.banners = []     # (文字, 颜色, 剩余帧)
        self.total_bounce = 0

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
            return
        t.shell = Shell(t, mx, my, t.turret, self.frame)
        t.shots += 1
        t.reload = RELOAD
        t.recoil = 6
        self.log("fire", f"{t.name}:ang={round(t.turret % 360, 1) % 360:.1f}:plan_bounce={t.plan[1]}")
        t.plan = None

    def update(self):
        for t in self.tanks:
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


# ---------------- 绘制 ----------------

def draw_floor(surf):
    surf.fill((22, 26, 34))
    pygame.draw.rect(surf, (34, 40, 50), ARENA)
    for x in range(ARENA.left, ARENA.right, 40):
        pygame.draw.line(surf, (40, 47, 58), (x, ARENA.top), (x, ARENA.bottom))
    for y in range(ARENA.top, ARENA.bottom, 40):
        pygame.draw.line(surf, (40, 47, 58), (ARENA.left, y), (ARENA.right, y))
    pygame.draw.rect(surf, (120, 128, 140), ARENA, 4, border_radius=6)
    # 中线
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
    # 履带
    for side in (-1, 1):
        pts = [rot(px, py + side * 22, t.body) for px, py in ((-30, -7), (30, -7), (30, 7), (-30, 7))]
        pygame.draw.polygon(surf, (40, 42, 48), [(t.x + a, t.y + b) for a, b in pts])
        for k in range(-24, 30, 10):
            off = (k + int(frame * 1.5 if (t.vx or t.vy) else 0)) % 60 - 30
            a1 = rot(off, side * 22 - 6, t.body)
            a2 = rot(off, side * 22 + 6, t.body)
            pygame.draw.line(surf, (70, 72, 80), (t.x + a1[0], t.y + a1[1]), (t.x + a2[0], t.y + a2[1]), 2)
    # 车身
    pts = [rot(px, py, t.body) for px, py in ((-26, -16), (26, -16), (26, 16), (-26, 16))]
    pygame.draw.polygon(surf, col, [(t.x + a, t.y + b) for a, b in pts])
    pygame.draw.polygon(surf, dark, [(t.x + a, t.y + b) for a, b in pts], 3)
    # 炮管（开炮后回缩）
    rec = t.recoil
    rad = math.radians(t.turret)
    bx0, by0 = t.x + math.cos(rad) * 8, t.y + math.sin(rad) * 8
    blen = BARREL_LEN - rec
    bx1, by1 = t.x + math.cos(rad) * blen, t.y + math.sin(rad) * blen
    pygame.draw.line(surf, dark, (bx0, by0), (bx1, by1), 16)
    pygame.draw.line(surf, col, (bx0, by0), (bx1, by1), 10)
    pygame.draw.circle(surf, (20, 20, 24), (int(bx1), int(by1)), 6)
    # 装弹动画：小黑球从车尾滚进炮管
    if t.shell is None and 0 < t.reload <= LOAD_ANIM:
        p = 1.0 - t.reload / LOAD_ANIM
        d = -30 + p * (blen - 6 + 30)
        lx, ly = t.x + math.cos(rad) * d, t.y + math.sin(rad) * d
        draw_ball(surf, lx, ly, 10)
    # 炮塔
    pygame.draw.circle(surf, dark, (int(t.x), int(t.y)), 15)
    pygame.draw.circle(surf, col, (int(t.x), int(t.y)), 12)
    # 装好的炮弹从炮口探出一点
    if t.shell is None and t.reload == 0:
        draw_ball(surf, bx1, by1, 9)


def draw_shell(surf, s):
    for i, (x, y) in enumerate(s.trail[:-1]):
        a = (i + 1) / len(s.trail)
        c = tuple(int(v * a) for v in s.owner.color)
        pygame.draw.circle(surf, c, (int(x), int(y)), max(2, int(SHELL_R * 0.45 * a)))
    draw_ball(surf, s.x, s.y, SHELL_R)


def draw_hud(surf, g, fonts):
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
    rule = tiny.render("最多弹3次", True, (130, 136, 150))
    t(rule, (W // 2 - 200 - rule.get_width() // 2, 38))
    el = mid.render(f"{e.label}", True, CORAL)
    t(el, (W - 24 - el.get_width(), 6))
    es = small.render(f"开炮 {e.shots}  命中 {e.hits}", True, (200, 210, 220))
    t(es, (W - 24 - es.get_width(), 40))


def draw(surf, g, fonts):
    draw_floor(surf)
    for (x, y, n, c) in g.sparks:
        rr = int(6 + (20 - n) * 1.6)
        pygame.draw.circle(surf, c, (int(x), int(y)), rr, 3)
    for t in g.tanks:
        draw_tank(surf, t, g.frame)
    for t in g.tanks:
        if t.shell is not None:
            draw_shell(surf, t.shell)
    draw_hud(surf, g, fonts)
    big = fonts[0]
    for i, (s, c, n) in enumerate(g.banners[-2:]):
        img = big.render(s, True, c)
        bg = pygame.Rect(0, 0, img.get_width() + 40, img.get_height() + 12)
        bg.center = (W // 2, 150 + i * 70)
        pygame.draw.rect(surf, (10, 12, 18), bg, border_radius=12)
        pygame.draw.rect(surf, c, bg, 3, border_radius=12)
        surf.blit(img, img.get_rect(center=bg.center))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true", help="自动玩家对战 AI 坦克")
    ap.add_argument("--record", help="录帧目录")
    ap.add_argument("--seconds", type=float, default=20)
    ap.add_argument("--auto-mp4", help="录完用 ffmpeg 合成 mp4")
    ap.add_argument("--seed", type=int, default=35)
    ap.add_argument("--save-frame", action="append", default=[], help="帧号:文件.png")
    a = ap.parse_args()

    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("小黑球炮弹战")
    fonts = load_fonts()
    clock = pygame.time.Clock()
    g = Game(a.seed)
    saves = {}
    for item in a.save_frame:
        n, path = item.split(":", 1)
        saves[int(n)] = path
    if a.record:
        os.makedirs(a.record, exist_ok=True)
    total = int(a.seconds * FPS)
    print(f"tankshell seed={a.seed}", flush=True)
    while g.frame < total:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                total = g.frame
        cur = g.frame
        g.update()
        g.frame = cur  # 绘制用当前帧号
        draw(screen, g, fonts)
        if a.record:
            pygame.image.save(screen, os.path.join(a.record, f"f{cur:05d}.png"))
        if cur in saves:
            pygame.image.save(screen, saves[cur])
        g.frame = cur + 1
        if not a.record:
            pygame.display.flip()
            if os.environ.get("SDL_VIDEODRIVER") != "dummy":
                clock.tick(FPS)
    p, e = g.player, g.enemy
    print(f"score={p.score}-{e.score} player_shots={p.shots} player_hits={p.hits} "
          f"enemy_shots={e.shots} enemy_hits={e.hits} bounces={g.total_bounce} "
          f"time={g.frame / FPS:.2f}s frames={g.frame} seed={a.seed}", flush=True)
    print("events=" + ",".join(g.events), flush=True)
    if a.record and a.auto_mp4:
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                "-i", os.path.join(a.record, "f%05d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", a.auto_mp4,
            ],
            check=True,
        )
        print("mp4:", a.auto_mp4, flush=True)
    pygame.quit()


if __name__ == "__main__":
    main()
