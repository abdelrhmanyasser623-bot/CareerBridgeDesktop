"""CareerBridge Desktop - "symbiote" edge effect (Tkinter Canvas only).

A living black ooze creeps along the window edges. When the mouse comes near an edge, glossy tendrils stretch out of
the ooze toward the cursor with an elastic, gooey motion, thin web strands stretch between neighbouring tendrils,
and a small black blob forms where they touch the pointer.
"""
import math
import random
import time

from sketch import clamp, ease_out, mix


class Symbiote:
    TAG = "sym"

    def __init__(self, cv, bg, dark, scale=1.0, anim=lambda: True):
        self.cv, self.bg, self.dark, self.sc, self.anim = cv, bg, dark, scale, anim
        self.black = "#020506"
        self.rim = "#46636a" if dark else "#53686c"
        self.hi = "#6f9298" if dark else "#7b9094"
        self.web = "#9fb9bc" if dark else "#6c8488"
        self.t0 = self.last = time.perf_counter()
        self.size = (0, 0)
        self.tend, self.edges, self.webs = [], [], []
        self.ooze, self.blob = [], None
        self.rnd = random.Random(5)

    # ---- construction
    def _build(self, W, H):
        cv, sc = self.cv, self.sc
        cv.delete(self.TAG)
        self.size = (W, H)
        tag = (self.TAG,)
        self.ooze = [cv.create_polygon(0, 0, 0, 0, 0, 0, fill=self.black, outline="", smooth=True, tags=tag) for _ in range(4)]
        sp = 46 * sc
        spec = (("top", [(x, 0, 0, 1) for x in self._steps(W, sp)]), ("bottom", [(x, H, 0, -1) for x in self._steps(W, sp)]),
                ("left", [(0, y, 1, 0) for y in self._steps(H, sp)]), ("right", [(W, y, -1, 0) for y in self._steps(H, sp)]))
        self.tend, self.edges = [], []
        for name, anchors in spec:
            row = []
            for ax, ay, nx, ny in anchors:
                td = dict(ax=ax, ay=ay, nx=nx, ny=ny, ph=self.rnd.uniform(0, 6.28), s=0.0, tx=ax + nx * 20, ty=ay + ny * 20,
                          vx=0.0, vy=0.0, pts=[], bow=self.rnd.choice((-1, 1)) * self.rnd.uniform(.4, 1.0),
                          poly=cv.create_polygon(0, 0, 0, 0, 0, 0, fill=self.black, outline=self.rim, width=1, smooth=True, tags=tag),
                          shine=cv.create_line(0, 0, 0, 0, fill=self.hi, width=1.5, smooth=True, capstyle="round", tags=tag))
                row.append(td)
                self.tend.append(td)
            self.edges.append(row)
        self.webs = [cv.create_line(0, 0, 0, 0, fill=self.web, width=1, smooth=True, state="hidden", tags=tag) for _ in range(170)]
        self.blob = cv.create_polygon(0, 0, 0, 0, 0, 0, fill=self.black, outline=self.rim, width=1.5, smooth=True, state="hidden", tags=tag)

    @staticmethod
    def _steps(length, sp):
        n = max(3, int(length / sp))
        return [length * (i + .5) / n for i in range(n)]

    def destroy(self):
        self.cv.delete(self.TAG)
        self.tend, self.edges, self.webs = [], [], []

    # ---- animation
    def update(self, W, H, mx, my, fade=1.0):
        if W < 50 or H < 50:
            return
        if abs(W - self.size[0]) > 30 or abs(H - self.size[1]) > 30 or not self.tend:
            self._build(W, H)
        cv, sc = self.cv, self.sc
        now = time.perf_counter()
        dt, self.last = clamp(now - self.last, 0, .1), now
        animate = self.anim()
        t = now - self.t0 if animate else 0.0
        grow = (ease_out((now - self.t0) / 1.6) if animate else 1.0) * fade
        R, Lmax = 300 * sc, 380 * sc
        total = 0.0
        for td in self.tend:
            ax, ay, nx, ny = td["ax"], td["ay"], td["nx"], td["ny"]
            L0 = (12 + 8 * math.sin(t * 1.3 + td["ph"]) + 5 * math.sin(t * 2.3 + td["ph"] * 2)) * sc
            sw = math.sin(t * .9 + td["ph"]) * .55
            dx, dy = nx * math.cos(sw) - ny * math.sin(sw), nx * math.sin(sw) + ny * math.cos(sw)
            s_t, L = 0.0, L0
            if mx is not None:
                ddx, ddy = mx - ax, my - ay
                dist = math.hypot(ddx, ddy) or 1
                s_t = ease_out(clamp(1 - dist / R))
            td["s"] += (s_t - td["s"]) * min(1, dt * 9)
            s = td["s"] * fade
            if s > .002 and mx is not None:
                reach = min(dist * .92, Lmax)
                L = L0 + (reach - L0) * s
                ux, uy = ddx / dist, ddy / dist
                dx, dy = dx * (1 - s) + ux * s, dy * (1 - s) + uy * s
                nrm = math.hypot(dx, dy) or 1
                dx, dy = dx / nrm, dy / nrm
            total += s
            tgx, tgy = ax + dx * L * grow, ay + dy * L * grow
            td["vx"] = (td["vx"] + (tgx - td["tx"]) * .20) * .74  # spring: the tip overshoots a little, like goo
            td["vy"] = (td["vy"] + (tgy - td["ty"]) * .20) * .74
            td["tx"] += td["vx"]
            td["ty"] += td["vy"]
            vx, vy = td["tx"] - ax, td["ty"] - ay
            ln = math.hypot(vx, vy) or 1
            px, py = -vy / ln, vx / ln
            m = 10 if s > .04 else 6
            amp = (6 + 16 * s) * sc
            pts, left, right = [], [], []
            for j in range(m + 1):
                u = j / m
                wob = math.sin(u * math.pi * 1.6 + t * 3.2 + td["ph"]) * amp * math.sin(u * math.pi) + td["bow"] * 24 * sc * s * math.sin(u * math.pi)
                x, y = ax + vx * u + px * wob, ay + vy * u + py * wob
                w = ((10 + 6 * s) * (1 - u) ** .85 + 1.4) * sc
                pts.append((x, y))
                left.append((x + px * w / 2, y + py * w / 2))
                right.append((x - px * w / 2, y - py * w / 2))
            td["pts"] = pts
            cv.coords(td["poly"], *[c for p in left + right[::-1] for c in p])
            cv.coords(td["shine"], *[c for (x, y), (lx, ly) in zip(pts[:int(m * .8)], left) for c in ((x + lx) / 2, (y + ly) / 2)])
            cv.itemconfigure(td["shine"], fill=mix(self.black, self.hi, .35 + .5 * s))
        # ooze that creeps along the edges and swells toward the mouse
        self._ooze(W, H, t, mx, my, fade)
        # web strands between neighbouring tendrils that are both reaching
        k = 0
        for row in self.edges:
            for a, b in zip(row, row[1:]):
                sm = min(a["s"], b["s"]) * fade
                if sm < .12 or not a["pts"] or not b["pts"]:
                    continue
                for u in (.45, .72, .95):
                    if k >= len(self.webs):
                        break
                    ia, ib = int(u * (len(a["pts"]) - 1)), int(u * (len(b["pts"]) - 1))
                    (x1, y1), (x2, y2) = a["pts"][ia], b["pts"][ib]
                    sag = 9 * sc * sm
                    cv.coords(self.webs[k], x1, y1, (x1 + x2) / 2 - a["nx"] * sag, (y1 + y2) / 2 - a["ny"] * sag, x2, y2)
                    cv.itemconfigure(self.webs[k], state="normal", fill=mix(self.bg, self.web, min(1, sm * 1.2)))
                    k += 1
        for j in range(k, len(self.webs)):
            cv.itemconfigure(self.webs[j], state="hidden")
        # blob where the strands meet the pointer
        if mx is not None and total > .9 and fade > .2:
            r0 = (8 + min(total, 8) * .9) * sc
            pts = []
            for i in range(14):
                a = 2 * math.pi * i / 14
                r = r0 * (1 + .22 * math.sin(t * 4 + i * 1.7) + .12 * math.sin(t * 6.3 + i * 2.9))
                pts += [mx + r * math.cos(a), my + r * math.sin(a)]
            cv.coords(self.blob, *pts)
            cv.itemconfigure(self.blob, state="normal")
        else:
            cv.itemconfigure(self.blob, state="hidden")

    def _ooze(self, W, H, t, mx, my, fade):
        cv, sc = self.cv, self.sc

        def depth(x, y, i):
            d = (7 + 4 * math.sin(t * 1.2 + i * .8) + 2.5 * math.sin(t * 2.3 + i * 1.7)) * sc
            if mx is not None:
                prox = clamp(1 - math.hypot(x - mx, y - my) / (170 * sc))
                d += 30 * sc * ease_out(prox)
            return d * fade
        n = 30 * sc
        top = [(x, depth(x, 0, i)) for i, x in enumerate(self._range(W, n))]
        bot = [(x, H - depth(x, H, i + 40)) for i, x in enumerate(self._range(W, n))]
        lef = [(depth(0, y, i + 80), y) for i, y in enumerate(self._range(H, n))]
        rig = [(W - depth(W, y, i + 120), y) for i, y in enumerate(self._range(H, n))]
        shapes = (top + [(W, 0), (0, 0)], bot + [(W, H), (0, H)], lef + [(0, H), (0, 0)], rig + [(W, H), (W, 0)])
        for item, pts in zip(self.ooze, shapes):
            cv.coords(item, *[c for p in pts for c in p])

    @staticmethod
    def _range(length, step):
        n = max(2, int(length / step))
        return [length * i / n for i in range(n + 1)]


# =====================================================================================================
# Letter-edge effect: black goo creeps along the edges of the letters near the pointer and tendrils stretch
# out of the letter edges toward it.
# =====================================================================================================
import os


def _find_font(bold):
    names = (["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/Library/Fonts/Arial Bold.ttf"] if bold else
             ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/Library/Fonts/Arial.ttf"])
    return next((p for p in names if os.path.exists(p)), None)


def glyph_edges(text, px, bold):
    """Outline pixels of the rendered text: (width, height, advance, ascent+descent, [(x, y, nx, ny)]) or None."""
    try:
        from PIL import Image, ImageDraw, ImageFont
        path = _find_font(bold)
        if not path or not text.strip():
            return None
        font = ImageFont.truetype(path, max(8, int(px)))
        adv = font.getlength(text)
        asc, desc = font.getmetrics()
        w, h = int(adv) + 12, asc + desc + 12
        img = Image.new("L", (w, h), 0)
        ImageDraw.Draw(img).text((4, 4), text, font=font, fill=255)
        pix, pts = img.load(), []
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if pix[x, y] > 127 and (pix[x - 1, y] < 128 or pix[x + 1, y] < 128 or pix[x, y - 1] < 128 or pix[x, y + 1] < 128):
                    if (x * 5 + y * 3) % 3 == 0:
                        gx, gy = pix[x - 1, y] - pix[x + 1, y], pix[x, y - 1] - pix[x, y + 1]
                        n = math.hypot(gx, gy) or 1
                        pts.append((x - 4, y - 4, gx / n, gy / n))
        return adv, asc + desc, pts
    except Exception:
        return None


class TextFX:
    CELL = 40

    def __init__(self, cv, bg, dark, scale=1.0, anim=lambda: True):
        self.cv, self.bg, self.dark, self.sc, self.anim = cv, bg, dark, scale, anim
        self.black = "#020506"
        self.rim = "#5d8087" if dark else "#53686c"
        self.hi = "#dfeeee"
        self.lines = []  # per text item: dict(item, c0, grid)
        self.dots = self.tends = self.shines = []
        self.slot = {}
        self.t0 = time.perf_counter()
        self.ok = False

    def add(self, item, text, px, bold):
        """Register a canvas text item (anchored at its centre). Returns False if no glyph outline is available."""
        cv = self.cv
        info = glyph_edges(text, px, bold)
        bb = cv.bbox(item)
        if not info or not bb:
            return False
        adv, lh, pts = info
        X0, Y0, X1, Y1 = bb
        sx, sy = (X1 - X0) / max(adv, 1), (Y1 - Y0) / max(lh, 1)
        c0 = cv.coords(item)
        mx0, my0 = (X0 + X1) / 2, (Y0 + Y1) / 2
        grid = {}
        for x, y, nx, ny in pts:
            dx, dy = X0 + x * sx - mx0, Y0 + y * sy - my0
            grid.setdefault((int(dx // self.CELL), int(dy // self.CELL)), []).append((dx, dy, nx, ny))
        self.lines.append(dict(item=item, c0=(c0[0], c0[1]), off=(mx0 - c0[0], my0 - c0[1]), grid=grid, n=len(self.lines)))
        return True

    def finish(self):
        cv, tag = self.cv, ("tfx",)
        self.dots = [cv.create_oval(0, 0, 1, 1, fill=self.black, outline="", state="hidden", tags=tag) for _ in range(150)]
        self.tends = [cv.create_polygon(0, 0, 0, 0, 0, 0, fill=self.black, outline=self.rim, width=1, smooth=True, splinesteps=3,
                                        state="hidden", tags=tag) for _ in range(40)]
        self.shines = [cv.create_line(0, 0, 0, 0, fill=self.hi, width=1, capstyle="round", state="hidden", tags=tag) for _ in range(40)]
        self.ok = bool(self.lines)

    def destroy(self):
        self.cv.delete("tfx")
        self.lines, self.ok = [], False

    def update(self, mx, my, fade=1.0):
        if not self.ok:
            return
        cv, sc = self.cv, self.sc
        t = (time.perf_counter() - self.t0) if self.anim() else 0.0
        R = 68 * sc
        cands = []
        if mx is not None and fade > .05:
            for ln in self.lines:
                cx, cy = cv.coords(ln["item"])[:2]
                rx, ry = mx - (cx + ln["off"][0]), my - (cy + ln["off"][1])
                gx, gy = int(rx // self.CELL), int(ry // self.CELL)
                reach = int(R // self.CELL) + 1
                for i in range(gx - reach, gx + reach + 1):
                    for j in range(gy - reach, gy + reach + 1):
                        for k, (dx, dy, nx, ny) in enumerate(ln["grid"].get((i, j), ())):
                            d = math.hypot(dx - rx, dy - ry)
                            if d < R:
                                cands.append((d, (ln["n"], i, j, k), cx + ln["off"][0] + dx, cy + ln["off"][1] + dy, nx, ny))
        cands.sort(key=lambda c: c[0])
        # ---- goo dots on the letter edges (stable slots so nothing flickers)
        want = {c[1]: c for c in cands[:150]}
        for key in [k for k in self.slot if k not in want]:
            cv.itemconfigure(self.dots[self.slot.pop(key)], state="hidden")
        free = [i for i in range(len(self.dots)) if i not in self.slot.values()]
        for key, c in want.items():
            if key not in self.slot:
                if not free:
                    continue
                self.slot[key] = free.pop()
            d, _, x, y, nx, ny = c
            s = ease_out(clamp(1 - d / R)) * fade
            r = (1.1 + 3.0 * s + .4 * math.sin(t * 5 + x * .3)) * sc
            cv.coords(self.dots[self.slot[key]], x + nx * .8 - r, y + ny * .8 - r, x + nx * .8 + r, y + ny * .8 + r)
            cv.itemconfigure(self.dots[self.slot[key]], state="normal")
        # ---- a few clean tendrils out of the letter edges, spaced apart, bending toward the pointer
        used, chosen = 0, []
        for c in cands:
            if used >= 18 or mx is None:
                break
            d, key, x, y, nx, ny = c
            s = ease_out(clamp(1 - d / R)) * fade
            if s < .1 or any(math.hypot(x - cx_, y - cy_) < 12 * sc for cx_, cy_ in chosen):
                continue
            chosen.append((x, y))
            ux, uy = (mx - x) / (d or 1), (my - y) / (d or 1)
            dx, dy = nx * (1 - .6 * s) + ux * .6 * s, ny * (1 - .6 * s) + uy * .6 * s
            nr = math.hypot(dx, dy) or 1
            dx, dy = dx / nr, dy / nr
            L = (10 + 36 * s) * sc
            px_, py_ = -dy, dx
            seed = (key[1] * 7 + key[2] * 13 + key[3]) % 17
            left, right, mid = [], [], []
            for j in range(6):
                u = j / 5
                wob = math.sin(u * math.pi * 1.3 + t * 3.6 + seed) * 1.8 * sc * math.sin(u * math.pi)
                bx, by = x + dx * L * u + px_ * wob, y + dy * L * u + py_ * wob
                w = ((5.2 + 1.6 * s) * (1 - u) ** .75 + .7) * sc
                left.append((bx + px_ * w / 2, by + py_ * w / 2))
                right.append((bx - px_ * w / 2, by - py_ * w / 2))
                mid.append((bx, by))
            cv.coords(self.tends[used], *[v for p in left + right[::-1] for v in p])
            cv.itemconfigure(self.tends[used], state="normal")
            cv.coords(self.shines[used], mid[0][0] + px_ * 1.2 * sc, mid[0][1] + py_ * 1.2 * sc, mid[2][0] + px_ * .9 * sc, mid[2][1] + py_ * .9 * sc)
            cv.itemconfigure(self.shines[used], state="normal", fill=mix(self.black, self.hi, .45 + .5 * s))
            used += 1
        for j in range(used, len(self.tends)):
            cv.itemconfigure(self.tends[j], state="hidden")
            cv.itemconfigure(self.shines[j], state="hidden")
