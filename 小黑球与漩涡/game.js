(() => {
  // src/game/levels.ts
  var ease = {
    spring: 52,
    damp: 15,
    flightCap: 2400
  };
  var LEVELS = [
    {
      id: 1,
      name: "\u6559\u5B66",
      hint: "\u5916\u5708\u7F69\u4F4F\u7403\u5C31\u80FD\u55B7\u3002\u7403\u672C\u8EAB\u4E0D\u52A8\uFF0C\u8F6C\u52A8\u55B7\u53E3\u8BA9\u865A\u7EBF\u5BF9\u51C6\u7EC8\u70B9\uFF0C\u518D\u5355\u51FB\u55B7\u51FA\u3002",
      ball: { x: 320, y: 200 },
      goal: { x: 1e3, y: 450, r: 58 },
      rift: { x: 860, y: 450, angle: -0.6 },
      outer: 240,
      kill: 44,
      hold: 128,
      launch: 560,
      flightK: 105e4,
      influence: 460,
      obstacles: [],
      ...ease
    },
    {
      id: 2,
      name: "\u8F6C\u5F2F",
      hint: "\u6B8B\u9AB8\u6321\u4F4F\u76F4\u7EBF\u3002\u628A\u88C2\u53E3\u504F\u5F00\uFF0C\u8BA9\u865A\u7EBF\u7ED5\u8FC7\u6B8B\u9AB8\u518D\u8FDB\u7EC8\u70B9\u3002",
      ball: { x: 280, y: 230 },
      goal: { x: 1046, y: 511, r: 64 },
      rift: { x: 900, y: 230, angle: 0.9 },
      outer: 200,
      kill: 34,
      hold: 104,
      launch: 420,
      flightK: 72e5,
      influence: 860,
      obstacles: [{ x: 448, y: 286, r: 60, kind: "debris", seed: 3.1 }],
      ...ease
    },
    {
      id: 3,
      name: "\u89C6\u754C",
      hint: "\u592A\u8FD1\u4F1A\u8D34\u4E0A\u6F29\u6DA1\u5FC3\uFF0C\u88C2\u53E3\u4F1A\u88AB\u6321\u4F4F\u3002\u5361\u5728\u4E24\u5708\u4E4B\u95F4\u518D\u55B7\u3002",
      ball: { x: 390, y: 360 },
      goal: { x: 1060, y: 360, r: 52 },
      rift: { x: 220, y: 200, angle: 0 },
      outer: 158,
      kill: 96,
      hold: 130,
      launch: 700,
      flightK: 32e4,
      influence: 340,
      obstacles: [],
      ...ease
    },
    {
      id: 4,
      name: "\u7A84\u7F1D",
      hint: "\u865A\u7EBF\u8981\u4ECE\u4E24\u5757\u865A\u7A7A\u788E\u77F3\u7684\u7F1D\u91CC\u7A7F\u8FC7\u53BB\u3002\u55B7\u53E3\u548C\u843D\u70B9\u90FD\u8981\u5BF9\u3002",
      ball: { x: 230, y: 385 },
      goal: { x: 1120, y: 385, r: 48 },
      rift: { x: 500, y: 240, angle: 0 },
      outer: 200,
      kill: 38,
      hold: 108,
      launch: 660,
      flightK: 16e4,
      influence: 280,
      obstacles: [
        { x: 705, y: 248, r: 96, kind: "rock", seed: 4.1 },
        { x: 705, y: 530, r: 96, kind: "rock", seed: 8.7 }
      ],
      ...ease
    },
    {
      id: 5,
      name: "\u7EC4\u5408",
      hint: "\u4E00\u6B21\u6446\u4F4D\u65E2\u8981\u5438\u5230\u7403\uFF0C\u53C8\u8981\u8BA9\u55B7\u51FA\u7684\u5F27\u7EBF\u7ED5\u8FC7\u6B8B\u9AB8\u3001\u94BB\u8FDB\u7EC8\u70B9\u3002",
      ball: { x: 240, y: 200 },
      goal: { x: 1006, y: 481, r: 60 },
      rift: { x: 980, y: 230, angle: 0.5 },
      outer: 200,
      kill: 34,
      hold: 104,
      launch: 420,
      flightK: 72e5,
      influence: 860,
      obstacles: [
        { x: 408, y: 256, r: 60, kind: "debris", seed: 5.4 },
        { x: 655, y: 308, r: 70, kind: "rock", seed: 1.3 },
        { x: 678, y: 528, r: 70, kind: "rock", seed: 9.1 }
      ],
      ...ease
    },
    {
      id: 6,
      name: "\u5C0F\u884C\u661F",
      hint: "\u5C0F\u884C\u661F\u4F1A\u6321\u8DEF\u3002\u7B49\u865A\u7EBF\u53D8\u9752\u518D\u55B7\uFF0C\u77F3\u5934\u8BA9\u5F00\u7684\u90A3\u4E00\u4E0B\u3002",
      ball: { x: 250, y: 360 },
      goal: { x: 1080, y: 360, r: 58 },
      rift: { x: 480, y: 230, angle: 0 },
      outer: 200,
      kill: 36,
      hold: 108,
      launch: 640,
      flightK: 14e4,
      influence: 260,
      obstacles: [
        {
          x: 680,
          y: 360,
          r: 48,
          kind: "rock",
          seed: 6.2,
          motion: { cx: 680, cy: 360, radius: 168, period: 7, phase: 0 }
        }
      ],
      ...ease
    },
    {
      id: 7,
      name: "\u79FB\u4E95",
      hint: "\u53E6\u4E00\u53E3\u4E95\u81EA\u5DF1\u5728\u8D70\u3002\u7B49\u5B83\u628A\u5F2F\u9053\u62D0\u5411\u7EC8\u70B9\uFF0C\u865A\u7EBF\u53D8\u9752\u518D\u55B7\u3002",
      ball: { x: 260, y: 170 },
      goal: { x: 1040, y: 550, r: 70 },
      rift: { x: 500, y: 250, angle: 0.4 },
      outer: 190,
      kill: 34,
      hold: 100,
      launch: 460,
      flightK: 42e4,
      influence: 320,
      obstacles: [{ x: 640, y: 340, r: 72, kind: "debris", seed: 7.1 }],
      wells: [
        {
          flightK: 95e5,
          flightCap: 2200,
          influence: 620,
          kill: 26,
          motion: { cx: 820, cy: 300, radius: 130, period: 6.5, phase: 1.2 }
        }
      ],
      ...ease
    },
    {
      id: 8,
      name: "\u5F39\u5C04",
      hint: "\u91D1\u5708\u4F1A\u628A\u7403\u5F39\u5F00\uFF0C\u4E0D\u7B97\u5931\u8D25\u3002\u865A\u7EBF\u8981\u5F39\u4E00\u4E0B\u518D\u8FDB\u7EC8\u70B9\u3002",
      ball: { x: 340, y: 300 },
      goal: { x: 860, y: 240, r: 100 },
      rift: { x: 500, y: 280, angle: 0.4 },
      outer: 150,
      kill: 30,
      hold: 90,
      launch: 640,
      flightK: 4e4,
      influence: 180,
      obstacles: [
        { x: 620, y: 250, r: 72, kind: "debris", seed: 8.2 },
        { x: 980, y: 560, r: 120, kind: "bounce", seed: 8.8 }
      ],
      ...ease
    },
    {
      id: 9,
      name: "\u7834\u7403",
      hint: "\u4E00\u53D1\u53EA\u7834\u4E00\u9897\u77F3\u7403\u3002\u4E24\u9897\u90FD\u7834\u4E86\uFF0C\u7EC8\u70B9\u624D\u4EAE\uFF0C\u518D\u55B7\u8FDB\u53BB\u3002",
      ball: { x: 240, y: 360 },
      goal: { x: 1100, y: 360, r: 54 },
      rift: { x: 480, y: 230, angle: 0 },
      outer: 200,
      kill: 36,
      hold: 108,
      launch: 620,
      flightK: 12e4,
      influence: 240,
      obstacles: [],
      targets: [
        { id: 1, x: 720, y: 200, r: 34 },
        { id: 2, x: 720, y: 530, r: 34 }
      ],
      ...ease
    }
  ];

  // src/game/types.ts
  var WORLD_W = 1280;
  var WORLD_H = 720;
  var BALL_R = 20;

  // src/game/physics.ts
  var STEP_HINT = 1 / 60;
  var FLIGHT_LIMIT = 7.5;
  var STILL_SPEED = 22;
  var STILL_TIME = 1.25;
  var GRAZE = 6;
  var RIFT_MARGIN = 10;
  function deathRadius(level) {
    return level.kill + BALL_R * 0.35;
  }
  function sampleOrbit(orbit, time) {
    const angle = orbit.phase + time / orbit.period * Math.PI * 2;
    return {
      x: orbit.cx + Math.cos(angle) * orbit.radius,
      y: orbit.cy + Math.sin(angle) * orbit.radius
    };
  }
  function placeObstacle(o, time) {
    if (!o.motion) return o;
    const p = sampleOrbit(o.motion, time);
    return { ...o, x: p.x, y: p.y };
  }
  function goalOpen(level, sim) {
    const targets = level.targets ?? [];
    return targets.every((t) => sim.broken.includes(t.id));
  }
  function createSim(level) {
    const sim = {
      ball: { x: level.ball.x, y: level.ball.y, vx: 0, vy: 0 },
      rift: { x: level.rift.x, y: level.rift.y, angle: level.rift.angle },
      phase: "aim",
      reason: null,
      launched: false,
      flightTime: 0,
      stillTime: 0,
      time: 0,
      broken: [],
      markX: level.ball.x,
      markY: level.ball.y,
      pulse: null
    };
    clampRift(sim, level);
    return sim;
  }
  function dist(ax, ay, bx, by) {
    return Math.hypot(ax - bx, ay - by);
  }
  function hitsCircle(x0, y0, x1, y1, cx, cy, r) {
    const dx = x1 - x0;
    const dy = y1 - y0;
    const len2 = dx * dx + dy * dy;
    let t = 0;
    if (len2 > 1e-8) {
      t = ((cx - x0) * dx + (cy - y0) * dy) / len2;
      if (t < 0) t = 0;
      else if (t > 1) t = 1;
    }
    const ex = x0 + dx * t - cx;
    const ey = y0 + dy * t - cy;
    return ex * ex + ey * ey <= r * r;
  }
  function killSim(sim, reason, pulse) {
    sim.phase = "dead";
    sim.reason = reason;
    sim.pulse = pulse;
    sim.ball.vx = 0;
    sim.ball.vy = 0;
  }
  function failSim(sim, level, reason) {
    sim.markX = sim.ball.x;
    sim.markY = sim.ball.y;
    if ((level.targets?.length ?? 0) > 0) {
      sim.ball.x = level.ball.x;
      sim.ball.y = level.ball.y;
      sim.ball.vx = 0;
      sim.ball.vy = 0;
      sim.launched = false;
      sim.phase = "aim";
      sim.flightTime = 0;
      sim.stillTime = 0;
      sim.reason = reason;
      sim.pulse = reason;
      return;
    }
    killSim(sim, reason, reason);
  }
  function pull(sim, x, y, flightK, flightCap, influence, dt) {
    const b = sim.ball;
    const dx = x - b.x;
    const dy = y - b.y;
    const d = Math.hypot(dx, dy) || 1e-4;
    if (d >= influence) return;
    const acc = Math.min(flightK / (d * d), flightCap);
    b.vx += dx / d * acc * dt;
    b.vy += dy / d * acc * dt;
  }
  function bounce(sim, x0, y0, cx, cy, rad) {
    const b = sim.ball;
    const d0 = Math.hypot(x0 - cx, y0 - cy);
    const d1 = Math.hypot(b.x - cx, b.y - cy);
    if (d1 >= rad && !hitsCircle(x0, y0, b.x, b.y, cx, cy, rad)) return false;
    const srcX = d0 > rad * 0.5 ? x0 : b.x;
    const srcY = d0 > rad * 0.5 ? y0 : b.y;
    let nx = srcX - cx;
    let ny = srcY - cy;
    let nd = Math.hypot(nx, ny) || 1;
    nx /= nd;
    ny /= nd;
    const vn = b.vx * nx + b.vy * ny;
    if (vn < 0) {
      b.vx -= 2 * vn * nx;
      b.vy -= 2 * vn * ny;
    }
    b.x = cx + nx * (rad + 2);
    b.y = cy + ny * (rad + 2);
    return true;
  }
  function clampRift(sim, level) {
    const minX = level.outer + RIFT_MARGIN;
    const maxX = WORLD_W - level.outer - RIFT_MARGIN;
    const minY = level.outer + RIFT_MARGIN;
    const maxY = WORLD_H - level.outer - RIFT_MARGIN;
    const loX = Math.min(minX, maxX);
    const hiX = Math.max(minX, maxX);
    const loY = Math.min(minY, maxY);
    const hiY = Math.max(minY, maxY);
    sim.rift.x = Math.max(loX, Math.min(hiX, sim.rift.x));
    sim.rift.y = Math.max(loY, Math.min(hiY, sim.rift.y));
    const stop = deathRadius(level) + 2;
    let dx = sim.rift.x - sim.ball.x;
    let dy = sim.rift.y - sim.ball.y;
    let d = Math.hypot(dx, dy);
    if (d >= stop) return;
    if (d < 1e-3) {
      dx = 1;
      dy = 0;
      d = 1;
    }
    sim.rift.x = sim.ball.x + dx / d * stop;
    sim.rift.y = sim.ball.y + dy / d * stop;
    sim.rift.x = Math.max(loX, Math.min(hiX, sim.rift.x));
    sim.rift.y = Math.max(loY, Math.min(hiY, sim.rift.y));
  }
  function inSuction(sim, level) {
    const d = dist(sim.ball.x, sim.ball.y, sim.rift.x, sim.rift.y);
    return d <= level.outer && d > deathRadius(level);
  }
  function tryEject(sim, level) {
    if (sim.phase !== "aim" || sim.launched) return false;
    const d = dist(sim.ball.x, sim.ball.y, sim.rift.x, sim.rift.y);
    if (d > level.outer || d <= deathRadius(level)) return false;
    const a = sim.rift.angle;
    sim.ball.vx = Math.cos(a) * level.launch;
    sim.ball.vy = Math.sin(a) * level.launch;
    sim.launched = true;
    sim.phase = "flight";
    sim.flightTime = 0;
    sim.stillTime = 0;
    sim.pulse = "eject";
    return true;
  }
  function step(sim, level, dt) {
    if (sim.phase === "win" || sim.phase === "dead") return;
    sim.time += dt;
    const b = sim.ball;
    if (!sim.launched) {
      b.vx = 0;
      b.vy = 0;
      return;
    }
    pull(sim, sim.rift.x, sim.rift.y, level.flightK, level.flightCap, level.influence, dt);
    for (const well of level.wells ?? []) {
      const p = sampleOrbit(well.motion, sim.time);
      pull(sim, p.x, p.y, well.flightK, well.flightCap, well.influence, dt);
    }
    const sp = Math.hypot(b.vx, b.vy);
    if (sp > 1500) {
      const s = 1500 / sp;
      b.vx *= s;
      b.vy *= s;
    }
    const x0 = b.x;
    const y0 = b.y;
    b.x += b.vx * dt;
    b.y += b.vy * dt;
    sim.flightTime += dt;
    if (Math.hypot(sim.rift.x - b.x, sim.rift.y - b.y) < deathRadius(level)) {
      failSim(sim, level, "shred");
      return;
    }
    for (const well of level.wells ?? []) {
      const p = sampleOrbit(well.motion, sim.time);
      if (Math.hypot(b.x - p.x, b.y - p.y) < well.kill + BALL_R * 0.35) {
        failSim(sim, level, "shred");
        return;
      }
    }
    for (const raw of level.obstacles) {
      const o = placeObstacle(raw, sim.time);
      if (o.kind === "bounce") {
        bounce(sim, x0, y0, o.x, o.y, BALL_R + o.r);
        continue;
      }
      if (Math.hypot(b.x - o.x, b.y - o.y) < BALL_R + o.r) {
        failSim(sim, level, "miss");
        return;
      }
    }
    for (const target of level.targets ?? []) {
      if (sim.broken.includes(target.id)) continue;
      const rad = BALL_R + target.r;
      if (Math.hypot(b.x - target.x, b.y - target.y) < rad || hitsCircle(x0, y0, b.x, b.y, target.x, target.y, rad)) {
        sim.broken = [...sim.broken, target.id];
        sim.markX = target.x;
        sim.markY = target.y;
        b.x = level.ball.x;
        b.y = level.ball.y;
        b.vx = 0;
        b.vy = 0;
        sim.launched = false;
        sim.phase = "aim";
        sim.flightTime = 0;
        sim.stillTime = 0;
        sim.pulse = "break";
        return;
      }
    }
    if (goalOpen(level, sim) && hitsCircle(x0, y0, b.x, b.y, level.goal.x, level.goal.y, level.goal.r + GRAZE)) {
      sim.phase = "win";
      sim.reason = null;
      sim.pulse = "win";
      b.vx = 0;
      b.vy = 0;
      return;
    }
    if (b.x < -36 || b.y < -36 || b.x > WORLD_W + 36 || b.y > WORLD_H + 36) {
      failSim(sim, level, "miss");
      return;
    }
    const speed = Math.hypot(b.vx, b.vy);
    if (speed < STILL_SPEED) sim.stillTime += dt;
    else sim.stillTime = 0;
    if (sim.stillTime > STILL_TIME || sim.flightTime > FLIGHT_LIMIT) {
      failSim(sim, level, "miss");
    }
  }
  function cloneSim(sim) {
    return {
      ball: { ...sim.ball },
      rift: { ...sim.rift },
      phase: sim.phase,
      reason: sim.reason,
      launched: sim.launched,
      flightTime: sim.flightTime,
      stillTime: sim.stillTime,
      time: sim.time,
      broken: [...sim.broken],
      markX: sim.markX,
      markY: sim.markY,
      pulse: null
    };
  }
  function predict(sim, level) {
    const pts = [];
    if (sim.phase !== "aim") return pts;
    const c = cloneSim(sim);
    if (!tryEject(c, level)) return pts;
    pts.push({ x: c.ball.x, y: c.ball.y, end: null });
    const limit = FLIGHT_LIMIT + STEP_HINT;
    for (let t = 0; t < limit; t += STEP_HINT) {
      step(c, level, STEP_HINT);
      if (c.phase !== "flight") {
        const end = c.phase === "win" ? "win" : c.pulse === "break" ? "break" : c.reason === "shred" ? "shred" : "miss";
        const ended = c.pulse === "break" || c.phase === "aim" && c.pulse;
        pts.push({ x: ended ? c.markX : c.ball.x, y: ended ? c.markY : c.ball.y, end });
        break;
      }
      pts.push({ x: c.ball.x, y: c.ball.y, end: null });
    }
    return pts;
  }
  var PHYSICS_STEP = STEP_HINT;

  // src/game/draw.ts
  var PALETTE = {
    bg0: "#07060e",
    bg1: "#140c18",
    cyan: "#3ad7ff",
    gold: "#f0a35a",
    danger: "#ff5d6c",
    ink: "#e7f3f8",
    matte: "#12141a"
  };
  var stars = Array.from({ length: 160 }, (_, i) => {
    const n = i * 1103515245 + 12345 >>> 0;
    return {
      x: n % 1e4 / 1e4 * WORLD_W,
      y: (n >>> 8) % 1e4 / 1e4 * WORLD_H,
      r: (n % 5 === 0 ? 1.7 : 0.7) + n % 3 * 0.15,
      a: 0.25 + n % 70 / 140,
      tw: 0.4 + n % 17 / 10
    };
  });
  function roundRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }
  function rockShape(ctx, o) {
    const steps = o.kind === "debris" ? 6 : 9;
    ctx.beginPath();
    for (let i = 0; i <= steps; i++) {
      const a = i / steps * Math.PI * 2 - 0.4;
      const jag = o.kind === "debris" ? 0.72 + (Math.sin(o.seed * 4 + i * 1.7) * 0.5 + 0.5) * 0.28 : 0.86 + (Math.sin(o.seed * 3 + i * 2.2) * 0.5 + 0.5) * 0.14;
      const rr = o.r * jag;
      const x = o.x + Math.cos(a) * rr;
      const y = o.y + Math.sin(a) * rr;
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.closePath();
  }
  function drawObstacle(ctx, o) {
    if (o.kind === "bounce") {
      ctx.save();
      ctx.beginPath();
      ctx.arc(o.x, o.y, o.r, 0, Math.PI * 2);
      const g2 = ctx.createRadialGradient(o.x - o.r * 0.3, o.y - o.r * 0.3, o.r * 0.1, o.x, o.y, o.r);
      g2.addColorStop(0, "#f0e2b0");
      g2.addColorStop(0.55, "#8a6a32");
      g2.addColorStop(1, "#2a2010");
      ctx.fillStyle = g2;
      ctx.fill();
      ctx.lineWidth = 4;
      ctx.strokeStyle = "rgba(240,200,90,0.95)";
      ctx.stroke();
      ctx.lineWidth = 1.5;
      ctx.strokeStyle = "rgba(58,215,255,0.7)";
      ctx.beginPath();
      ctx.arc(o.x, o.y, o.r * 0.62, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
      return;
    }
    ctx.save();
    rockShape(ctx, o);
    const g = ctx.createRadialGradient(o.x - o.r * 0.3, o.y - o.r * 0.35, o.r * 0.1, o.x, o.y, o.r);
    if (o.kind === "debris") {
      g.addColorStop(0, "#a07848");
      g.addColorStop(0.45, "#4a3428");
      g.addColorStop(1, "#1c1410");
    } else {
      g.addColorStop(0, "#5a6e7c");
      g.addColorStop(0.5, "#243038");
      g.addColorStop(1, "#10161c");
    }
    ctx.fillStyle = g;
    ctx.fill();
    ctx.lineWidth = 3;
    ctx.strokeStyle = o.kind === "debris" ? "rgba(240,163,90,0.95)" : "rgba(150,220,235,0.8)";
    ctx.stroke();
    ctx.clip();
    ctx.strokeStyle = o.kind === "debris" ? "rgba(240,163,90,0.25)" : "rgba(58,215,255,0.18)";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(o.x - o.r, o.y);
    ctx.lineTo(o.x + o.r * 0.2, o.y - o.r * 0.15);
    ctx.lineTo(o.x + o.r * 0.1, o.y + o.r * 0.45);
    ctx.stroke();
    ctx.restore();
  }
  function drawOrbit(ctx, orbit) {
    ctx.save();
    ctx.strokeStyle = "rgba(58,215,255,0.38)";
    ctx.lineWidth = 1.5;
    ctx.setLineDash([5, 9]);
    ctx.beginPath();
    ctx.arc(orbit.cx, orbit.cy, orbit.radius, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }
  function drawWell(ctx, well, time) {
    const p = sampleOrbit(well.motion, time);
    ctx.save();
    ctx.translate(p.x, p.y);
    ctx.rotate(time * 1.4);
    ctx.strokeStyle = "rgba(255,120,90,0.9)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(0, 0, 18, 0.2, Math.PI * 1.5);
    ctx.stroke();
    ctx.rotate(time);
    ctx.strokeStyle = "rgba(240,200,90,0.8)";
    ctx.beginPath();
    ctx.arc(0, 0, 10, 0, Math.PI * 1.3);
    ctx.stroke();
    ctx.restore();
    ctx.save();
    ctx.strokeStyle = "rgba(255,120,90,0.45)";
    ctx.lineWidth = 1;
    ctx.setLineDash([3, 6]);
    ctx.beginPath();
    ctx.arc(p.x, p.y, well.kill + 8, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }
  function drawTarget(ctx, target) {
    ctx.save();
    const g = ctx.createRadialGradient(target.x - 6, target.y - 8, 4, target.x, target.y, target.r);
    g.addColorStop(0, "#8d97a3");
    g.addColorStop(0.6, "#3c4652");
    g.addColorStop(1, "#161b22");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(target.x, target.y, target.r, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(240,163,90,0.9)";
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.strokeStyle = "rgba(231,236,240,0.55)";
    ctx.beginPath();
    ctx.moveTo(target.x - target.r * 0.45, target.y - target.r * 0.1);
    ctx.lineTo(target.x - target.r * 0.05, target.y + target.r * 0.15);
    ctx.lineTo(target.x + target.r * 0.35, target.y - target.r * 0.25);
    ctx.stroke();
    ctx.restore();
  }
  function drawGoal(ctx, level, time, open) {
    const { x, y, r } = level.goal;
    ctx.save();
    ctx.globalAlpha = open ? 1 : 0.35;
    ctx.translate(x, y);
    const glow = ctx.createRadialGradient(0, 0, r * 0.2, 0, 0, r * 1.35);
    glow.addColorStop(0, "rgba(58,215,255,0.28)");
    glow.addColorStop(0.6, "rgba(58,215,255,0.06)");
    glow.addColorStop(1, "rgba(58,215,255,0)");
    ctx.fillStyle = glow;
    ctx.beginPath();
    ctx.arc(0, 0, r * 1.35, 0, Math.PI * 2);
    ctx.fill();
    ctx.rotate(time * 0.6);
    ctx.strokeStyle = "rgba(240,163,90,0.85)";
    ctx.lineWidth = 3;
    ctx.setLineDash([8, 10]);
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.stroke();
    ctx.rotate(-time * 1.1);
    ctx.strokeStyle = "rgba(58,215,255,0.95)";
    ctx.lineWidth = 2;
    ctx.setLineDash([4, 8]);
    ctx.lineDashOffset = -time * 30;
    ctx.beginPath();
    ctx.arc(0, 0, r * 0.72, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
    ctx.save();
    ctx.globalAlpha = open ? 1 : 0.28;
    ctx.font = "600 15px 'Noto Sans SC', 'WenQuanYi Zen Hei', sans-serif";
    ctx.fillStyle = "rgba(231,243,248,0.8)";
    ctx.textAlign = "center";
    ctx.fillText(open ? "\u7EC8\u70B9" : "\u672A\u5F00", x, y + r + 22);
    ctx.restore();
  }
  function drawVortex(ctx, sim, level, time, hot) {
    const { x, y, angle } = sim.rift;
    const sucked = Math.hypot(sim.ball.x - x, sim.ball.y - y) <= level.outer && sim.phase === "aim";
    ctx.save();
    ctx.translate(x, y);
    const field = ctx.createRadialGradient(0, 0, level.kill, 0, 0, level.outer);
    field.addColorStop(0, hot ? "rgba(255,93,108,0.22)" : "rgba(240,163,90,0.16)");
    field.addColorStop(0.45, "rgba(58,215,255,0.06)");
    field.addColorStop(1, "rgba(58,215,255,0)");
    ctx.fillStyle = field;
    ctx.beginPath();
    ctx.arc(0, 0, level.outer, 0, Math.PI * 2);
    ctx.fill();
    ctx.lineWidth = sucked ? 2.5 : 1.5;
    ctx.strokeStyle = sucked ? "rgba(58,215,255,0.9)" : "rgba(58,215,255,0.45)";
    ctx.setLineDash([7, 9]);
    ctx.lineDashOffset = -time * 36;
    ctx.beginPath();
    ctx.arc(0, 0, level.outer, 0, Math.PI * 2);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.beginPath();
    ctx.arc(0, 0, level.kill, 0, Math.PI * 2);
    const hole = ctx.createRadialGradient(0, 0, 2, 0, 0, level.kill);
    hole.addColorStop(0, "#000000");
    hole.addColorStop(0.7, "#07040a");
    hole.addColorStop(1, "#14080c");
    ctx.fillStyle = hole;
    ctx.fill();
    ctx.lineWidth = 3;
    ctx.strokeStyle = hot ? PALETTE.danger : "rgba(240,163,90,0.95)";
    ctx.stroke();
    ctx.rotate(angle);
    for (let i = 0; i < 3; i++) {
      ctx.beginPath();
      const start = Math.PI * (0.75 + i * 0.7);
      const sweep = 2.4;
      const r0 = level.kill + 10;
      const r1 = level.outer * (0.78 + i * 0.06);
      for (let k = 0; k <= 28; k++) {
        const t = k / 28;
        const a = start + sweep * t;
        const rr = r0 + (r1 - r0) * t;
        const px = Math.cos(a) * rr;
        const py = Math.sin(a) * rr;
        if (k === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.strokeStyle = i === 1 ? "rgba(240,163,90,0.9)" : "rgba(58,215,255,0.72)";
      ctx.lineWidth = i === 1 ? 3.5 : 2;
      ctx.stroke();
    }
    ctx.beginPath();
    ctx.moveTo(level.outer * 0.62, -15);
    ctx.lineTo(level.outer + 28, 0);
    ctx.lineTo(level.outer * 0.62, 15);
    ctx.closePath();
    const beam = ctx.createLinearGradient(level.outer * 0.5, 0, level.outer + 28, 0);
    beam.addColorStop(0, "rgba(58,215,255,0.15)");
    beam.addColorStop(1, "rgba(240,220,170,0.95)");
    ctx.fillStyle = beam;
    ctx.fill();
    ctx.restore();
  }
  function drawBall(ctx, sim) {
    const { x, y, vx, vy } = sim.ball;
    const speed = Math.hypot(vx, vy);
    let lx = sim.rift.x - x;
    let ly = sim.rift.y - y;
    if (speed > 40) {
      lx = vx;
      ly = vy;
    }
    const ll = Math.hypot(lx, ly) || 1;
    lx /= ll;
    ly /= ll;
    const sideX = -ly;
    const sideY = lx;
    ctx.save();
    ctx.translate(x, y);
    ctx.fillStyle = "rgba(0,0,0,0.35)";
    ctx.beginPath();
    ctx.ellipse(3, 5, BALL_R * 0.86, BALL_R * 0.7, 0, 0, Math.PI * 2);
    ctx.fill();
    const g = ctx.createRadialGradient(-6, -8, 2, 0, 2, BALL_R);
    g.addColorStop(0, "#4a4e58");
    g.addColorStop(0.38, "#23262e");
    g.addColorStop(1, "#07080c");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(0, 0, BALL_R, 0, Math.PI * 2);
    ctx.fill();
    ctx.lineWidth = 1.5;
    ctx.strokeStyle = "rgba(255,255,255,0.16)";
    ctx.stroke();
    for (const s of [-1, 1]) {
      const ex = sideX * 7.2 * s + lx * 1.5;
      const ey = sideY * 7.2 * s + ly * 1.5;
      ctx.fillStyle = "#f4f7fb";
      ctx.beginPath();
      ctx.ellipse(ex, ey, 4.3, 5.5, Math.atan2(ly, lx), 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#141820";
      ctx.beginPath();
      ctx.arc(ex + lx * 1.5, ey + ly * 1.5, 1.8, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }
  function drawPreview(ctx, pts) {
    if (pts.length < 2) return;
    const end = pts[pts.length - 1]?.end;
    ctx.save();
    ctx.lineWidth = 2;
    ctx.setLineDash([2, 7]);
    ctx.strokeStyle = end === "win" ? "rgba(58,215,255,0.85)" : end === "break" ? "rgba(190,230,170,0.9)" : end === "shred" ? "rgba(255,93,108,0.8)" : "rgba(240,163,90,0.75)";
    ctx.beginPath();
    pts.forEach((p, i) => i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y));
    ctx.stroke();
    ctx.setLineDash([]);
    const last = pts[pts.length - 1];
    if (!last) return;
    ctx.fillStyle = ctx.strokeStyle;
    ctx.beginPath();
    ctx.arc(last.x, last.y, end === "win" ? 7 : 5, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }
  function drawWorld(ctx, sim, level, time, shake, pts, particles) {
    ctx.save();
    const mag = shake * 12;
    ctx.translate(Math.sin(time * 46) * mag, Math.cos(time * 39) * mag);
    const bg = ctx.createLinearGradient(0, 0, 0, WORLD_H);
    bg.addColorStop(0, PALETTE.bg0);
    bg.addColorStop(1, PALETTE.bg1);
    ctx.fillStyle = bg;
    ctx.fillRect(-40, -40, WORLD_W + 80, WORLD_H + 80);
    const nebulaL = ctx.createRadialGradient(180, 560, 20, 220, 560, 420);
    nebulaL.addColorStop(0, "rgba(240,163,90,0.16)");
    nebulaL.addColorStop(1, "rgba(240,163,90,0)");
    ctx.fillStyle = nebulaL;
    ctx.fillRect(0, 0, WORLD_W, WORLD_H);
    const nebulaR = ctx.createRadialGradient(1040, 140, 10, 1040, 160, 380);
    nebulaR.addColorStop(0, "rgba(58,215,255,0.12)");
    nebulaR.addColorStop(1, "rgba(58,215,255,0)");
    ctx.fillStyle = nebulaR;
    ctx.fillRect(0, 0, WORLD_W, WORLD_H);
    for (const s of stars) {
      const tw = 0.65 + Math.sin(time * s.tw + s.x) * 0.35;
      ctx.globalAlpha = s.a * tw;
      ctx.fillStyle = s.x % 2 === 0 ? "#d7f6ff" : "#f6e2c4";
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    ctx.strokeStyle = "rgba(58,215,255,0.12)";
    ctx.lineWidth = 1;
    roundRect(ctx, 16, 16, WORLD_W - 32, WORLD_H - 32, 18);
    ctx.stroke();
    drawGoal(ctx, level, time, goalOpen(level, sim));
    for (const o of level.obstacles) {
      if (o.motion) drawOrbit(ctx, o.motion);
    }
    for (const well of level.wells ?? []) drawOrbit(ctx, well.motion);
    for (const o of level.obstacles) drawObstacle(ctx, placeObstacle(o, sim.time));
    for (const well of level.wells ?? []) drawWell(ctx, well, sim.time);
    for (const target of level.targets ?? []) {
      if (!sim.broken.includes(target.id)) drawTarget(ctx, target);
    }
    const hot = Math.hypot(sim.ball.x - sim.rift.x, sim.ball.y - sim.rift.y) < deathRadius(level) * 1.18;
    if (sim.phase === "aim") drawPreview(ctx, pts);
    drawVortex(ctx, sim, level, time, hot);
    for (const p of particles) {
      ctx.globalAlpha = Math.max(0, p.life / p.max);
      ctx.fillStyle = p.color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    if (sim.phase !== "dead") drawBall(ctx, sim);
    ctx.restore();
  }

  // ../tmp/pack-src/play.ts
  var KEY = "black-ball-vortex-v1";
  function readUnlocked() {
    try {
      const n = Number(localStorage.getItem(KEY) || "1");
      if (n >= 5) return Math.min(LEVELS.length, Math.max(n, 6));
      if (n >= 1 && n <= LEVELS.length) return n;
    } catch {
    }
    return 1;
  }
  function writeUnlocked(n) {
    try {
      localStorage.setItem(KEY, String(Math.max(readUnlocked(), Math.min(LEVELS.length, n))));
    } catch {
    }
  }
  function world(canvas, clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    return {
      x: (clientX - rect.left) / rect.width * WORLD_W,
      y: (clientY - rect.top) / rect.height * WORLD_H
    };
  }
  function burst(list, x, y, color, count, speed) {
    for (let i = 0; i < count; i++) {
      const a = i / count * Math.PI * 2;
      const s = speed * (0.45 + Math.random() * 0.7);
      const max = 0.45 + Math.random() * 0.45;
      list.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, life: max, max, r: 1.6 + Math.random() * 2.2, color });
    }
  }
  var app = document.querySelector("#app");
  if (!app) throw new Error("missing app");
  var screen = "title";
  var levelIndex = 0;
  var epoch = 0;
  var unlocked = readUnlocked();
  function renderShell() {
    unlocked = readUnlocked();
    if (screen === "title") {
      app.innerHTML = `
      <section class="poster-screen">
        <div class="poster-scrim"></div>
        <div class="panel title-card">
          <p class="eyebrow">\u865A\u7A7A\u63A2\u6D4B \xB7 \u77ED\u8DDD\u8DC3\u8FC1</p>
          <h1>\u5C0F\u9ED1\u7403\u4E0E\u6F29\u6DA1</h1>
          <p class="lede">\u6446\u597D\u88C2\u53E3\uFF0C\u628A\u63A2\u6D4B\u7403\u5438\u8FDB\u53BB\uFF0C\u518D\u6CBF\u55B7\u53E3\u5C04\u51FA\u6765\u3002\u5F15\u529B\u4F1A\u628A\u5F39\u9053\u62D0\u5F2F\u3002</p>
          <div class="row">
            <button type="button" class="btn btn-primary" id="start">\u5F00\u59CB\u8DC3\u8FC1</button>
            ${unlocked > 1 ? `<button type="button" class="btn" id="cont">\u7EE7\u7EED</button>` : ""}
          </div>
          <p class="fine chapter-label">\u7B2C\u4E00\u5927\u5173 \xB7 \u6446\u4F4D</p>
          <div class="level-row" id="ch1"></div>
          <p class="fine chapter-label">\u7B2C\u4E8C\u5927\u5173 \xB7 \u5E72\u6270</p>
          <div class="level-row" id="ch2"></div>
          <p class="fine">\u62D6\u88C2\u53E3\u79FB\u52A8 \xB7 \u62D6\u5916\u5708\u6216\u53F3\u952E\u65CB\u8F6C \xB7 \u6EDA\u8F6E\u5FAE\u8C03\u55B7\u53E3 \xB7 \u5355\u51FB\u55B7\u51FA \xB7 R \u91CD\u6765 \xB7 \u7403\u55B7\u51FA\u524D\u4E0D\u52A8</p>
        </div>
      </section>`;
      document.querySelector("#start")?.addEventListener("click", () => startLevel(0));
      document.querySelector("#cont")?.addEventListener("click", () => startLevel(Math.min(unlocked, LEVELS.length) - 1));
      for (const lv of LEVELS) {
        const row = document.querySelector(lv.id <= 5 ? "#ch1" : "#ch2");
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "level-pip";
        btn.disabled = lv.id > unlocked;
        btn.innerHTML = `<span class="num">${lv.id}</span>${lv.name}`;
        btn.addEventListener("click", () => startLevel(lv.id - 1));
        row?.appendChild(btn);
      }
      return;
    }
    if (screen === "end") {
      app.innerHTML = `
      <section class="poster-screen">
        <div class="poster-scrim"></div>
        <div class="panel title-card">
          <p class="eyebrow">\u6821\u51C6\u5B8C\u6210</p>
          <h1>\u5750\u6807\u5DF2\u7ECF\u5BF9\u51C6</h1>
          <p class="lede">\u4E24\u5927\u5173\u90FD\u8FC7\u53BB\u4E86\u3002\u6446\u4F4D\u3001\u65F6\u673A\u3001\u5F39\u5C04\u3001\u7834\u76EE\u6807\uFF0C\u63A2\u6D4B\u7403\u90FD\u843D\u5230\u4E86\u8BE5\u53BB\u7684\u5730\u65B9\u3002</p>
          <div class="row">
            <button type="button" class="btn btn-primary" id="again">\u518D\u6765\u4E00\u6B21</button>
            <button type="button" class="btn" id="back">\u8FD4\u56DE\u6807\u9898</button>
          </div>
        </div>
      </section>`;
      document.querySelector("#again")?.addEventListener("click", () => startLevel(0));
      document.querySelector("#back")?.addEventListener("click", () => {
        screen = "title";
        renderShell();
      });
      return;
    }
    const level = LEVELS[levelIndex];
    app.innerHTML = `
    <section class="play">
      <header class="hud">
        <div class="hud-title">
          <span class="num">${String(level.id).padStart(2, "0")}</span>
          <div>
            <strong>${level.id > 5 ? "\u7B2C\u4E8C\u5927\u5173 \xB7 " : "\u7B2C\u4E00\u5927\u5173 \xB7 "}${level.name}</strong>
            <p class="status" id="status">\u672A\u5165\u5438\u7A0B</p>
          </div>
        </div>
        <div class="row">
          <button type="button" class="btn btn-primary" id="fire">\u55B7\u51FA</button>
          <button type="button" class="btn" id="reset">\u91CD\u6765</button>
        </div>
      </header>
      <div class="stage">
        <div class="frame">
          <canvas id="c"></canvas>
          <p class="toast" id="toast" hidden></p>
          <div class="banner" id="banner" hidden></div>
        </div>
      </div>
      <footer class="hint">
        <p>${level.hint}</p>
        <p class="fine">\u62D6\u88C2\u53E3\u79FB\u52A8 \xB7 \u62D6\u5916\u5708\u6216\u53F3\u952E\u65CB\u8F6C\u55B7\u53E3 \xB7 \u6EDA\u8F6E\u5FAE\u8C03 \xB7 \u5355\u51FB\u7A7A\u767D\u5904\u55B7\u51FA \xB7 R \u91CD\u6765 \xB7 \u7403\u55B7\u51FA\u524D\u4E0D\u52A8</p>
      </footer>
    </section>`;
    const canvas = document.querySelector("#c");
    if (!(canvas instanceof HTMLCanvasElement)) return;
    play(canvas, level, epoch);
  }
  function startLevel(index) {
    levelIndex = index;
    epoch += 1;
    screen = "play";
    renderShell();
  }
  function play(canvas, level, token) {
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const sim = createSim(level);
    const particles = [];
    let shake = 0;
    let acc = 0;
    let last = performance.now();
    let flashTimer = 0;
    const status = document.querySelector("#status");
    const toast = document.querySelector("#toast");
    const banner = document.querySelector("#banner");
    const fireBtn = document.querySelector("#fire");
    const showToast = (text) => {
      if (!(toast instanceof HTMLElement)) return;
      toast.hidden = false;
      toast.textContent = text;
      window.clearTimeout(flashTimer);
      flashTimer = window.setTimeout(() => {
        toast.hidden = true;
      }, 900);
    };
    const fire = () => {
      if (sim.phase !== "aim") return;
      const d = Math.hypot(sim.ball.x - sim.rift.x, sim.ball.y - sim.rift.y);
      if (d > level.outer) {
        showToast("\u8FD8\u5728\u5438\u7A0B\u5916\u9762");
        return;
      }
      if (d <= deathRadius(level)) return;
      tryEject(sim, level);
    };
    document.querySelector("#fire")?.addEventListener("click", fire);
    document.querySelector("#reset")?.addEventListener("click", () => startLevel(levelIndex));
    const onKey = (e) => {
      if (epoch !== token) return;
      if (e.key === "r" || e.key === "R") {
        e.preventDefault();
        startLevel(levelIndex);
      }
    };
    const onWheel = (e) => {
      if (epoch !== token || sim.phase !== "aim") return;
      e.preventDefault();
      let steps = e.deltaY;
      if (e.deltaMode === 0) steps = e.deltaY / 100;
      else if (e.deltaMode === 2) steps = e.deltaY * 16;
      steps = Math.max(-2, Math.min(2, steps));
      sim.rift.angle += steps * 0.012;
    };
    window.addEventListener("keydown", onKey);
    canvas.addEventListener("wheel", onWheel, { passive: false });
    canvas.addEventListener("pointerdown", (e) => {
      if (sim.phase !== "aim") return;
      const pos = world(canvas, e.clientX, e.clientY);
      const dx = pos.x - sim.rift.x;
      const dy = pos.y - sim.rift.y;
      const d = Math.hypot(dx, dy);
      const body = level.hold * 0.72;
      let mode = "click";
      if (e.button === 2) mode = "rotate";
      else if (d < body) mode = "move";
      else if (d < level.outer * 1.08) mode = "rotate";
      const startX = e.clientX;
      const startY = e.clientY;
      const grabX = pos.x - sim.rift.x;
      const grabY = pos.y - sim.rift.y;
      canvas.setPointerCapture(e.pointerId);
      const move = (ev) => {
        const p = world(canvas, ev.clientX, ev.clientY);
        if (mode === "move") {
          sim.rift.x = p.x - grabX;
          sim.rift.y = p.y - grabY;
          clampRift(sim, level);
        } else if (mode === "rotate") {
          sim.rift.angle = Math.atan2(p.y - sim.rift.y, p.x - sim.rift.x);
        } else if (Math.hypot(ev.clientX - startX, ev.clientY - startY) > 6) {
          mode = "click";
        }
      };
      const up = (ev) => {
        canvas.removeEventListener("pointermove", move);
        canvas.removeEventListener("pointerup", up);
        if (mode === "click" && ev.button === 0 && Math.hypot(ev.clientX - startX, ev.clientY - startY) < 6) fire();
      };
      canvas.addEventListener("pointermove", move);
      canvas.addEventListener("pointerup", up);
    });
    canvas.addEventListener("contextmenu", (e) => e.preventDefault());
    let shown = null;
    const frame = (now) => {
      if (epoch !== token) return;
      const dt = Math.min(0.05, (now - last) / 1e3);
      last = now;
      acc += dt;
      let guard = 0;
      while (acc >= PHYSICS_STEP && guard < 6) {
        step(sim, level, PHYSICS_STEP);
        acc -= PHYSICS_STEP;
        guard++;
      }
      const pulse = sim.pulse;
      sim.pulse = null;
      if (pulse === "eject") {
        shake = Math.min(1, shake + 0.45);
        burst(particles, sim.ball.x, sim.ball.y, "#f0a35a", 18, 220);
      } else if (pulse === "win") {
        shake = 0.7;
        burst(particles, level.goal.x, level.goal.y, "#3ad7ff", 28, 260);
        writeUnlocked(level.id + 1);
      } else if (pulse === "break") {
        shake = 0.45;
        burst(particles, sim.markX, sim.markY, "#d6e8c8", 16, 160);
        showToast("\u6253\u788E\u4E86\u4E00\u9897");
      } else if (pulse === "shred" || pulse === "miss") {
        shake = 1;
        const x = sim.phase === "aim" ? sim.markX : sim.ball.x;
        const y = sim.phase === "aim" ? sim.markY : sim.ball.y;
        burst(particles, x, y, pulse === "shred" ? "#ff5d6c" : "#f0a35a", 22, 180);
        if (sim.phase === "aim") showToast(pulse === "shred" ? "\u88AB\u4E9A\u7A7A\u95F4\u6495\u788E" : "\u8DC3\u8FC1\u5750\u6807\u7B97\u9519");
      }
      if (sim.phase === "flight" && Math.random() < 0.7) {
        particles.push({ x: sim.ball.x, y: sim.ball.y, vx: 0, vy: 0, life: 0.28, max: 0.28, r: 2.2, color: "rgba(58,215,255,0.8)" });
      }
      for (const p of particles) {
        p.life -= dt;
        p.x += p.vx * dt;
        p.y += p.vy * dt;
        p.vx *= 0.98;
        p.vy *= 0.98;
      }
      if (particles.length > 180) particles.splice(0, particles.length - 180);
      for (let i = particles.length - 1; i >= 0; i--) if (particles[i].life <= 0) particles.splice(i, 1);
      shake *= Math.pow(0.04, dt);
      const sucked = sim.phase === "aim" && inSuction(sim, level);
      const left = (level.targets?.length ?? 0) - sim.broken.length;
      if (status) {
        const label = sim.phase === "flight" ? "\u98DE\u884C\u4E2D" : sim.phase === "win" ? "\u5DF2\u8FDB\u5165\u7EC8\u70B9" : sim.phase === "dead" ? "\u8DC3\u8FC1\u4E2D\u65AD" : sucked ? "\u5DF2\u5438\u4F4F" : "\u672A\u5165\u5438\u7A0B";
        status.textContent = left > 0 ? `${label} \xB7 \u8FD8\u5269 ${left}` : label;
        status.className = sucked ? "status on" : "status";
      }
      if (fireBtn instanceof HTMLButtonElement) fireBtn.disabled = sim.phase !== "aim";
      if (banner instanceof HTMLElement) {
        const key = sim.phase === "dead" ? `dead-${sim.reason}` : sim.phase === "win" ? "win" : "";
        if (key !== shown) {
          shown = key;
          if (sim.phase === "dead") {
            banner.hidden = false;
            banner.innerHTML = `<h2>${sim.reason === "shred" ? "\u88AB\u4E9A\u7A7A\u95F4\u6495\u788E" : "\u8DC3\u8FC1\u5750\u6807\u7B97\u9519"}</h2><button type="button" class="btn btn-primary" id="retry">\u91CD\u6765</button>`;
            document.querySelector("#retry")?.addEventListener("click", () => startLevel(levelIndex));
          } else if (sim.phase === "win") {
            banner.hidden = false;
            const last2 = levelIndex >= LEVELS.length - 1;
            banner.innerHTML = `<h2>\u8DC3\u8FC1\u5B8C\u6210</h2><button type="button" class="btn btn-primary" id="next">${last2 ? "\u6821\u51C6\u5B8C\u6210" : "\u4E0B\u4E00\u5173"}</button>`;
            document.querySelector("#next")?.addEventListener("click", () => {
              if (last2) {
                screen = "end";
                epoch += 1;
                renderShell();
              } else startLevel(levelIndex + 1);
            });
          } else {
            banner.hidden = true;
            banner.innerHTML = "";
          }
        }
      }
      const rect = canvas.getBoundingClientRect();
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      const bw = Math.max(1, Math.round(rect.width * dpr));
      const bh = Math.max(1, Math.round(rect.height * dpr));
      if (canvas.width !== bw || canvas.height !== bh) {
        canvas.width = bw;
        canvas.height = bh;
      }
      ctx.setTransform(bw / WORLD_W, 0, 0, bh / WORLD_H, 0, 0);
      const pts = sim.phase === "aim" ? predict(sim, level) : [];
      drawWorld(ctx, sim, level, now / 1e3, shake, pts, particles);
      requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  }
  renderShell();
})();
