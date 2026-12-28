"""CareerBridge Desktop - hand-drawn animated capsule button (Tkinter Canvas only, no extra libraries).

SketchArt draws, on any canvas: a floating black capsule button, thin wobbling pen lines that grow out from
underneath it, and a small cartoon hand at their end. CapsuleButton wraps it as a normal widget.
"""
import math
import random
import time
import tkinter as tk


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * max(0.0, min(1.0, t))) for x, y in zip(a, b))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    return 1 - (1 - clamp(x)) ** 3


def ease_io(x):
    x = clamp(x)
    return 3 * x * x - 2 * x ** 3


def ease_back(x, c=.9):
    x = clamp(x) - 1
    return 1 + (c + 1) * x ** 3 + c * x ** 2


def pill_points(cx, cy, w, h, n=9):
    r = min(h, w) / 2
    x0, x1 = cx - w / 2 + r, cx + w / 2 - r
    pts = []
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n
        pts += [x1 + r * math.cos(a), cy + r * math.sin(a)]
    for i in range(n + 1):
        a = math.pi / 2 + math.pi * i / n
        pts += [x0 + r * math.cos(a), cy + r * math.sin(a)]
    return pts


def capsule_pts(x1, y1, x2, y2, r, n=6):
    """Polygon around the segment (x1,y1)-(x2,y2) with round caps (used for fingers)."""
    ang = math.atan2(y2 - y1, x2 - x1)
    pts = []
    for i in range(n + 1):
        a = ang - math.pi / 2 + math.pi * i / n
        pts += [x2 + r * math.cos(a), y2 + r * math.sin(a)]
    for i in range(n + 1):
        a = ang + math.pi / 2 + math.pi * i / n
        pts += [x1 + r * math.cos(a), y1 + r * math.sin(a)]
    return pts


def circle_pts(cx, cy, r, n=12):
    return [c for i in range(n) for c in (cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n))]


def pill_samples(cx, cy, w, h, n=72):
    """n points along the outline of a pill with outward normals: [(x, y, nx, ny)]."""
    r = h / 2
    straight = max(w - h, 0.0)
    per = 2 * straight + math.pi * h
    out = []
    for i in range(n):
        d = per * i / n
        if d < straight:  # top edge, left -> right
            out.append((cx - straight / 2 + d, cy - r, 0, -1))
        elif d < straight + math.pi * r:  # right cap
            a = -math.pi / 2 + (d - straight) / r
            out.append((cx + straight / 2 + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a)))
        elif d < 2 * straight + math.pi * r:  # bottom edge, right -> left
            out.append((cx + straight / 2 - (d - straight - math.pi * r), cy + r, 0, 1))
        else:  # left cap
            a = math.pi / 2 + (d - 2 * straight - math.pi * r) / r
            out.append((cx - straight / 2 + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a)))
    return out


class PillFX:
    """Symbiote edge for a capsule: a breathing black ooze rim, tendrils that stretch toward the pointer with web
    strands between them, and a white glint (a sliver on the rim plus a tiny fang) that slides toward the pointer."""

    N, K = 72, 16

    def __init__(self, cv, tag, bg, dark, sc, reach=26.0, radius=64.0):
        self.cv, self.tag, self.bg, self.dark, self.sc = cv, tag, bg, dark, sc
        self.reach, self.R = reach * sc, radius * sc
        self.black = "#020506"
        self.rim = "#46636a" if dark else "#53686c"
        self.web = "#9fb9bc" if dark else "#6c8488"
        self.rnd = random.Random(9)
        self.ang = -2.3
        self.tend = [dict(s=0.0, tx=0.0, ty=0.0, vx=0.0, vy=0.0, ph=self.rnd.uniform(0, 6.28), inited=False) for _ in range(self.K)]

    def make_under(self):
        cv, tag = self.cv, (self.tag,)
        self.ooze = cv.create_polygon(0, 0, 0, 0, 0, 0, fill=self.black, outline=self.rim, width=1, smooth=True, splinesteps=4, tags=tag)
        for td in self.tend:
            td["poly"] = cv.create_polygon(0, 0, 0, 0, 0, 0, fill=self.black, outline="", smooth=True, splinesteps=3, state="hidden", tags=tag)
        self.webs = [cv.create_line(0, 0, 0, 0, fill=self.web, width=1, smooth=True, state="hidden", tags=tag) for _ in range(2 * self.K)]

    def make_over(self):
        cv, tag = self.cv, (self.tag,)
        self.sliver = cv.create_polygon(0, 0, 0, 0, 0, 0, fill="#ffffff", outline="", state="hidden", tags=tag)
        self.fang = cv.create_polygon(0, 0, 0, 0, 0, 0, fill="#ffffff", outline="", state="hidden", tags=tag)

    def hide(self):
        for it in (self.ooze, self.sliver, self.fang, *self.webs, *[t["poly"] for t in self.tend]):
            self.cv.itemconfigure(it, state="hidden")

    def update(self, cx, cy, w, h, ptr, t, al, dt, animate):
        cv, sc = self.cv, self.sc
        pts = pill_samples(cx, cy, w, h, self.N)
        # ---- breathing ooze rim (bulges toward the pointer)
        ring = []
        for i, (x, y, nx, ny) in enumerate(pts):
            off = (2.6 + (1.6 * math.sin(t * 1.6 + i * .45) + .9 * math.sin(t * 2.7 + i * .85)) * (1 if animate else 0)) * sc
            if ptr is not None:
                d = math.hypot(x - ptr[0], y - ptr[1])
                off += 9 * sc * ease_out(clamp(1 - d / (self.R * .8)))
            ring += [x + nx * off * al, y + ny * off * al]
        cv.coords(self.ooze, *ring)
        cv.itemconfigure(self.ooze, state="normal", fill=mix(self.bg, self.black, al), outline=mix(self.bg, self.rim, al * .5))
        # ---- tendrils
        step = self.N // self.K
        for k, td in enumerate(self.tend):
            x, y, nx, ny = pts[(k * step + 2) % self.N]
            s_t, dist, ux, uy = 0.0, 1.0, nx, ny
            if ptr is not None:
                ddx, ddy = ptr[0] - x, ptr[1] - y
                dist = math.hypot(ddx, ddy) or 1
                if ddx * nx + ddy * ny > -4 * sc:  # only reach toward the pointer when it is on the outer side
                    s_t = ease_out(clamp(1 - dist / self.R))
                ux, uy = ddx / dist, ddy / dist
            td["s"] += (s_t - td["s"]) * min(1, dt * 10)
            s = td["s"] * al
            if s < .03:
                cv.itemconfigure(td["poly"], state="hidden")
                td["inited"] = False
                continue
            dx, dy = nx * (1 - .8 * s) + ux * .8 * s, ny * (1 - .8 * s) + uy * .8 * s
            nr = math.hypot(dx, dy) or 1
            dx, dy = dx / nr, dy / nr
            L = min(self.reach, dist * .92) * s
            tgx, tgy = x + dx * L, y + dy * L
            if not td["inited"]:
                td["tx"], td["ty"], td["vx"], td["vy"], td["inited"] = x, y, 0.0, 0.0, True
            td["vx"] = (td["vx"] + (tgx - td["tx"]) * .24) * .72  # elastic tip
            td["vy"] = (td["vy"] + (tgy - td["ty"]) * .24) * .72
            td["tx"] += td["vx"]
            td["ty"] += td["vy"]
            vx, vy = td["tx"] - x, td["ty"] - y
            ln = math.hypot(vx, vy) or 1
            px_, py_ = -vy / ln, vx / ln
            left, right, mid = [], [], []
            for j in range(6):
                u = j / 5
                wob = math.sin(u * math.pi * 1.5 + t * 4 + td["ph"]) * (2.5 + 3 * s) * sc * math.sin(u * math.pi) * (1 if animate else 0)
                bx, by = x + vx * u + px_ * wob, y + vy * u + py_ * wob
                ww = ((6.5 + 2 * s) * (1 - u) ** .8 + .9) * sc
                left.append((bx + px_ * ww / 2, by + py_ * ww / 2))
                right.append((bx - px_ * ww / 2, by - py_ * ww / 2))
                mid.append((bx, by))
            td["mid"] = mid
            cv.coords(td["poly"], *[c for p in left + right[::-1] for c in p])
            cv.itemconfigure(td["poly"], state="normal", fill=mix(self.bg, self.black, al), outline=mix(self.bg, self.rim, al * .7))
        # ---- web strands between neighbouring tendrils that both reach
        wk = 0
        for k in range(self.K):
            a, b = self.tend[k], self.tend[(k + 1) % self.K]
            sm = min(a["s"], b["s"]) * al
            if sm < .2 or "mid" not in a or "mid" not in b or a["poly"] is None:
                continue
            if cv.itemcget(a["poly"], "state") != "normal" or cv.itemcget(b["poly"], "state") != "normal":
                continue
            for j in (3, 5):
                if wk >= len(self.webs):
                    break
                (x1, y1), (x2, y2) = a["mid"][j], b["mid"][j]
                sag = 3.5 * sc * sm
                nx_, ny_ = pts[(k * step + 2) % self.N][2:4]
                cv.coords(self.webs[wk], x1, y1, (x1 + x2) / 2 - nx_ * sag, (y1 + y2) / 2 - ny_ * sag, x2, y2)
                cv.itemconfigure(self.webs[wk], state="normal", fill=mix(self.bg, self.web, min(1, sm * 1.3)))
                wk += 1
        for j in range(wk, len(self.webs)):
            cv.itemconfigure(self.webs[j], state="hidden")
        # ---- white glint: the point on the rim facing the pointer
        if ptr is not None:
            tgt = math.atan2(ptr[1] - cy, ptr[0] - cx)
            out = max(0.0, math.hypot((ptr[0] - cx) / max(w / 2, 1), (ptr[1] - cy) / max(h / 2, 1)) - 1)
            prox = clamp(1 - out * (h / 2) / (self.R * 1.5))
        else:
            tgt, prox = -2.3 + (math.sin(t * .6) * .5 if animate else 0), 0.0
        self.ang += ((tgt - self.ang + math.pi) % (2 * math.pi) - math.pi) * min(1, dt * 9)
        best = min(range(self.N), key=lambda i: abs(((math.atan2(pts[i][1] - cy, pts[i][0] - cx) - self.ang + math.pi) % (2 * math.pi)) - math.pi))
        gi = (.28 + .72 * prox) * al
        ring_i = [pts[(best + o) % self.N] for o in range(-4, 5)]
        outer, inner = [], []
        for o, (x, y, nx, ny) in zip(range(-4, 5), ring_i):
            tap = math.cos(o / 4 * math.pi / 2) ** 1.4 * (2.6 + 1.6 * prox) * sc
            outer.append((x + nx * .6 * sc, y + ny * .6 * sc))
            inner.append((x - nx * tap, y - ny * tap))
        cv.coords(self.sliver, *[c for p in outer + inner[::-1] for c in p])
        cv.itemconfigure(self.sliver, state="normal", fill=mix(self.black, "#ffffff", gi))
        x, y, nx, ny = pts[best]
        tx_, ty_ = -ny, nx
        tip = (3 + 9 * prox) * sc
        cv.coords(self.fang, x + tx_ * 3.2 * sc - nx * .5 * sc, y + ty_ * 3.2 * sc - ny * .5 * sc,
                  x - tx_ * 3.2 * sc - nx * .5 * sc, y - ty_ * 3.2 * sc - ny * .5 * sc, x + nx * tip, y + ny * tip)
        cv.itemconfigure(self.fang, state="normal" if prox > .08 else "hidden", fill=mix(self.black, "#ffffff", min(1, gi + .1)))


class SketchArt:
    def __init__(self, cv, tag, text, command=None, *, bg, dark, accent="#0c8f82", art=True, font_size=15,
                 scale=1.0, anim=lambda: True, instant=False, fx=True, reach=26.0, radius=64.0, avatar=None, subtext=None):
        self.cv, self.tag, self.text, self.command = cv, tag, text, command
        self.avatar, self.subtext = avatar, subtext
        self.bg, self.dark, self.accent, self.art, self.sc, self.anim = bg, dark, accent, art, scale, anim
        self.t0 = self.last = time.perf_counter()
        self.hover = self.pressed = False
        self.s, self.gl, self.fade = 1.0, 0.0, 1.0
        self.closing = self.closed = False
        self.cx = self.cy = 0.0
        self.w, self.h, self.L, self.hand_s, self.point = 240.0, 56.0, 120.0, 1.0, 165.0
        self.instant = instant
        self.ink = "#e6efee" if dark else "#14181a"
        self.pill = "#05090a" if dark else "#101416"
        self.skin = "#f4efe6" if dark else "#ffffff"
        self.hand_ink = "#0b1214" if dark else "#14181a"  # the hand keeps a dark outline in both modes
        rnd = random.Random(11)
        self.defs = [dict(off=o, amp=rnd.uniform(7, 14), ph=rnd.uniform(0, 6.28), k=rnd.choice((1.0, 1.5, 2.0)), delay=.14 * i)
                     for i, o in enumerate((-.36, -.13, .13, .36))]
        self.jit, self.jt, self.jk = [(0, 0)] * 200, 0.0, 0
        mk = lambda **kw: cv.create_polygon(0, 0, 0, 0, 0, 0, tags=(tag,), **kw)
        self.layers = [mk(fill=bg, outline="") for _ in range(5)]
        self.fx = PillFX(cv, tag, bg, dark, scale, reach, radius) if fx else None
        if self.fx:
            self.fx.make_under()
        self.strokes = [cv.create_line(0, 0, 0, 0, fill=self.ink, width=2, smooth=True, capstyle="round", state="hidden", tags=(tag,))
                        for _ in range(4)]
        self.echo = [cv.create_line(0, 0, 0, 0, fill=self.ink, width=1, smooth=True, capstyle="round", state="hidden", tags=(tag,))
                     for _ in range(2)]
        self.hand = {}
        if art:
            ow = 2.2
            for name, fill in (("cuff", accent), ("palm", self.skin), ("b1", self.skin), ("b2", self.skin), ("b3", self.skin),
                               ("thumb", self.skin), ("index", self.skin)):
                self.hand[name] = mk(fill=fill, outline=self.hand_ink, width=ow, smooth=name in ("palm",), joinstyle="round", state="hidden")
            self.creases = [cv.create_line(0, 0, 0, 0, fill=self.hand_ink, width=1.6, capstyle="round", state="hidden", tags=(tag,)) for _ in range(2)]
            self.ticks = [cv.create_line(0, 0, 0, 0, fill=self.ink, width=2, capstyle="round", state="hidden", tags=(tag,)) for _ in range(3)]
        btn = (tag, tag + "_btn")
        self.body = cv.create_polygon(0, 0, 0, 0, 0, 0, fill=bg, outline=bg, width=1.5, tags=btn)
        if self.fx:
            self.fx.make_over()
        fs = -max(10, round(font_size * scale * 1.1))
        self.label = cv.create_text(0, 0, text="" if avatar else text, fill=bg, font=("Segoe UI", fs, "bold"), tags=btn)
        if avatar:
            self.av_bg = cv.create_oval(0, 0, 1, 1, fill=accent, outline="", tags=btn)
            self.av_tx = cv.create_text(0, 0, text=avatar, fill=bg, font=("Segoe UI", fs, "bold"), tags=btn)
            self.nm = cv.create_text(0, 0, text=text, fill=bg, anchor="w", font=("Segoe UI", fs, "bold"), tags=btn)
            self.sub = cv.create_text(0, 0, text=subtext or "", fill=bg, anchor="w", font=("Segoe UI", -max(9, round(font_size * scale * .85))), tags=btn)
        cv.tag_bind(tag + "_btn", "<Enter>", self._enter, add="+")
        cv.tag_bind(tag + "_btn", "<Leave>", self._leave, add="+")
        cv.tag_bind(tag + "_btn", "<ButtonPress-1>", self._press, add="+")
        cv.tag_bind(tag + "_btn", "<ButtonRelease-1>", self._release, add="+")

    # ---- events
    def _enter(self, e=None):
        if not self.closing:
            self.hover = True
            self.cv.configure(cursor="hand2")

    def _leave(self, e=None):
        self.hover = self.pressed = False
        self.cv.configure(cursor="")

    def _press(self, e=None):
        if not self.closing:
            self.pressed = True

    def _release(self, e=None):
        was = self.pressed
        self.pressed = False
        if was and self.hover and self.command and not self.closing:
            self.cv.after(140, self.command)  # let the press-down animation play first

    def restart(self):
        self.t0 = self.last = time.perf_counter()
        self.fade, self.closing, self.closed = 1.0, False, False

    def close(self):
        self.closing = True

    def set_state(self, state):
        for it in self._all():
            self.cv.itemconfigure(it, state=state)

    def _all(self):
        return [*self.layers, *self.strokes, *self.echo, *self.hand.values(), *(getattr(self, "creases", [])),
                *(getattr(self, "ticks", [])), self.body, self.label]

    def layout(self, cx, cy, w, h, L=120.0, hand_s=1.0, point=165.0):
        self.cx, self.cy, self.w, self.h, self.L, self.hand_s, self.point = cx, cy, w, h, L, hand_s, point

    # ---- drawing
    def update(self):
        now = time.perf_counter()
        dt, self.last = clamp(now - self.last, 0, .1), now
        t = 1e6 if (self.instant or not self.anim()) else now - self.t0
        animate = self.anim()
        tgt = .93 if self.pressed else (1.06 if self.hover else 1.0)
        self.s += (tgt - self.s) * min(1, dt * 14)
        self.gl += ((1.0 if self.hover else 0.0) - self.gl) * min(1, dt * 8)
        if self.closing:
            self.fade = max(0.0, self.fade - dt * 3.2)
            if self.fade <= 0:
                self.closed = True
        a_in = ease_out(t / .6)
        al = a_in * self.fade
        S = self.s * (.82 + .18 * a_in) * (1 + (1 - self.fade) * .08)
        bob = math.sin(t * 1.8) * 3 * a_in * self.sc if (self.art and animate) else 0.0
        cx, cy = self.cx, self.cy + bob
        w, h = self.w * S, self.h * S
        cv, bg, g = self.cv, self.bg, self.gl
        # shadow + glow layers (largest first)
        if self.dark:
            spec = [(18 + 6 * g, 0, mix(bg, self.accent, (.05 + .07 * g) * al)), (10 + 4 * g, 0, mix(bg, self.accent, (.10 + .10 * g) * al)),
                    (4, 0, mix(bg, self.accent, (.18 + .14 * g) * al)), (6, 12 + 3 * g, mix(bg, "#000000", .25 * al)), (2, 8 + 2 * g, mix(bg, "#000000", .45 * al))]
        else:
            spec = [(14 + 6 * g, 10 + 4 * g, mix(bg, "#000000", (.05 + .04 * g) * al)), (8 + 4 * g, 7 + 3 * g, mix(bg, "#000000", (.08 + .05 * g) * al)),
                    (3, 4 + 2 * g, mix(bg, "#000000", (.14 + .06 * g) * al))]
        for i, item in enumerate(self.layers):
            if i < len(spec):
                ex, dy, col = spec[i]
                cv.coords(item, *pill_points(cx, cy + dy, w + 2 * ex * self.sc, h + 2 * ex * self.sc))
                cv.itemconfigure(item, fill=col, state="normal")
            else:
                cv.itemconfigure(item, state="hidden")
        cv.coords(self.body, *pill_points(cx, cy, w, h))
        ring = mix(self.pill, self.accent, .55) if self.dark else mix(self.pill, "#ffffff", .16)
        cv.itemconfigure(self.body, fill=mix(bg, self.pill, al), outline=mix(bg, ring, al), state="normal")
        if self.avatar:
            r_ = h / 2 - 5 * self.sc
            ax_ = cx - w / 2 + h / 2
            cv.coords(self.av_bg, ax_ - r_, cy - r_, ax_ + r_, cy + r_)
            cv.itemconfigure(self.av_bg, fill=mix(bg, self.accent, al))
            cv.coords(self.av_tx, ax_, cy)
            cv.itemconfigure(self.av_tx, fill=mix(bg, "#ffffff", al))
            cv.coords(self.nm, cx - w / 2 + h + 2 * self.sc, cy - 8 * self.sc)
            cv.itemconfigure(self.nm, fill=mix(bg, "#ffffff", al))
            cv.coords(self.sub, cx - w / 2 + h + 2 * self.sc, cy + 9 * self.sc)
            cv.itemconfigure(self.sub, fill=mix(bg, "#9fb4b6", al))
        else:
            cv.coords(self.label, cx, cy)
            cv.itemconfigure(self.label, fill=mix(bg, "#ffffff", al), state="normal")
        if self.fx:
            ptr = self._pointer()
            self.fx.update(cx, cy, w, h, ptr, t if t < 1e5 else now - self.t0, al, dt, animate)
        if self.art:
            self._sketch(t, cx, cy, w, h, S, animate)
        for item in (self.body, self.fx.sliver if self.fx else self.body, self.fx.fang if self.fx else self.body, self.label):
            cv.tag_raise(item)
        if self.avatar:
            for item in (self.av_bg, self.av_tx, self.nm, self.sub):
                cv.tag_raise(item)

    def _pointer(self):
        try:
            cv = self.cv
            px, py = cv.winfo_pointerx() - cv.winfo_rootx(), cv.winfo_pointery() - cv.winfo_rooty()
            if 0 <= px <= cv.winfo_width() and 0 <= py <= cv.winfo_height():
                return (px, py)
        except tk.TclError:
            pass
        return None

    def _sketch(self, t, cx, cy, w, h, S, animate):
        cv, sc = self.cv, self.sc
        if self.t_jit(t):
            self.jit = [(random.uniform(-.8, .8), random.uniform(-.8, .8)) for _ in range(200)]
        ax, ay = cx, cy + h * .30
        sway = math.sin(t * 1.3) * 4 * sc if animate else 0
        ex, ey = ax + sway, cy + h / 2 + self.L * sc
        n = 18
        ink = mix(self.bg, self.ink, self.fade)
        for i, d in enumerate(self.defs):
            r = ease_io((t - .7 - d["delay"]) / 1.1)
            item = self.strokes[i]
            if r <= .01 or self.fade <= 0:
                cv.itemconfigure(item, state="hidden")
                if i < 2:
                    cv.itemconfigure(self.echo[i], state="hidden")
                continue
            pts = []
            for j in range(n):
                u = j / (n - 1)
                sx = ax + d["off"] * self.w * S
                x = sx + (ex - sx) * ease_io(u) + d["amp"] * sc * math.sin(u * math.pi * d["k"] + d["ph"]) * math.sin(u * math.pi)
                y = ay + (ey - ay) * u + math.sin(u * math.pi * 2 + d["ph"]) * 3 * sc
                if animate:
                    x += math.sin(t * 1.7 + d["ph"] + u * 4.5) * 3.4 * u * sc
                    y += math.cos(t * 1.3 + d["ph"] + u * 3.0) * 1.6 * u * sc
                pts.append((x, y))
            m = r * (n - 1)
            k = int(m)
            vis = pts[:k + 1]
            if k < n - 1:
                fx = m - k
                vis.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * fx, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * fx))
            if len(vis) < 2:
                continue
            flat = [c for p in vis for c in p]
            cv.coords(item, *flat)
            cv.itemconfigure(item, state="normal", fill=ink)
            if i < 2:  # a thinner second stroke next to it: the "drawn twice with a pen" look
                cv.coords(self.echo[i], *[c + (2.6 if q % 2 == 0 else 1.6) for q, c in enumerate(flat)])
                cv.itemconfigure(self.echo[i], state="normal", fill=ink)
        hp = clamp((t - 2.0) / .55)
        if hp <= 0 or self.fade <= 0:
            for it in (*self.hand.values(), *self.creases, *self.ticks):
                cv.itemconfigure(it, state="hidden")
            return
        hs = ease_back(hp) * self.hand_s * sc * 1.0
        rot = math.radians(self.point + (math.sin(t * 2.2) * (5 + 7 * self.gl) if animate else 0))
        c, s_ = math.cos(rot), math.sin(rot)
        tap = (math.sin(t * 3.2) * .5 + .5) ** 2 * 5 * sc if animate else 0
        ox = ex - (0 * c - 18 * s_) * hs + s_ * tap
        oy = ey - (0 * s_ + 18 * c) * hs - c * tap
        self.jk = 0

        def T(x, y):
            jx, jy = self.jit[self.jk % 200]
            self.jk += 1
            return (ox + (x * c - y * s_) * hs + jx, oy + (x * s_ + y * c) * hs + jy)

        def put(name, pts):
            cv.coords(self.hand[name], *[v for x, y in zip(pts[0::2], pts[1::2]) for v in T(x, y)])
            cv.itemconfigure(self.hand[name], state="normal", outline=mix(self.bg, self.hand_ink, self.fade))
        put("cuff", [-17, 4, 17, 4, 19, 18, -19, 18])
        put("palm", [-16, 7, 16, 7, 18, -20, 12, -30, -12, -30, -18, -20])
        put("b1", circle_pts(9, -30, 8))
        put("b2", circle_pts(17, -23, 7.5))
        put("b3", circle_pts(20.5, -13, 6.8))
        put("thumb", capsule_pts(-16, -8, -27, -20, 5.5))
        put("index", capsule_pts(-8, -26, -8, -64, 6.2))
        for it, (x1, y1, x2, y2) in zip(self.creases, ((4, -12, 12, -15), (-2, -5, 6, -7))):
            cv.coords(it, *T(x1, y1), *T(x2, y2))
            cv.itemconfigure(it, state="normal", fill=mix(self.bg, self.hand_ink, self.fade))
        show = self.gl > .3 or (math.sin(t * 3.0) > .2 and animate)
        for it, ang in zip(self.ticks, (-55, 0, 55)):
            a = math.radians(ang)
            tipx, tipy = -8, -64
            cv.coords(it, *T(tipx + math.sin(a) * 11, tipy - math.cos(a) * 11 - 2), *T(tipx + math.sin(a) * 19, tipy - math.cos(a) * 19 - 2))
            cv.itemconfigure(it, state="normal" if show else "hidden", fill=ink)
        for it in (*self.hand.values(), *self.creases, *self.ticks):
            cv.tag_raise(it)
        cv.tag_raise(self.body)
        cv.tag_raise(self.label)

    def t_jit(self, t):
        if t - self.jt > .14 or t < self.jt:
            self.jt = t
            return True
        return False


class CapsuleButton(tk.Canvas):
    """A capsule button as a normal Tk widget, with the symbiote edge effect and the white glint.
    art=True adds the sketch lines and the cartoon hand underneath. `margin` is the room kept around the pill for the
    goo, the tendrils and the glow."""

    def __init__(self, parent, text, command, *, bg, dark, accent="#0c8f82", art=False, width=210, height=64, pill=None,
                 line=70, hand=.75, font_size=14, scale=1.0, anim=lambda: True, point=165.0, margin=30,
                 avatar=None, subtext=None):
        sc, m = scale, margin
        pw, ph = pill or (width - 2 * m, 40)
        W = int(max(width, pw + 2 * m) * sc)
        H = int((max(height, ph + 2 * m) if art else ph + 2 * m) * sc)
        super().__init__(parent, width=W, height=H, bg=bg, highlightthickness=0, bd=0)
        self.art = SketchArt(self, "cb", text, command, bg=bg, dark=dark, accent=accent, art=art, font_size=font_size,
                             scale=sc, anim=anim, instant=not art, reach=m - 4, radius=m + 34, avatar=avatar, subtext=subtext)
        self.art.layout(W / 2, (ph / 2 + m) * sc, pw * sc, ph * sc, line, hand, point)
        self._anim = anim
        self._aid = self.after(30, self._loop)
        self.bind("<Destroy>", self._stop, add="+")

    def restart(self):
        self.art.restart()

    def _stop(self, e=None):
        if e is None or e.widget is self:
            try:
                self.after_cancel(self._aid)
            except (tk.TclError, ValueError):
                pass

    def _loop(self):
        try:
            if not self.winfo_exists():
                return
            if self.winfo_viewable():
                self.art.update()
            self._aid = self.after(34, self._loop)
        except tk.TclError:
            pass
