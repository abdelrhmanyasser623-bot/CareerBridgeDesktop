"""CareerBridge Desktop - GUI (CustomTkinter): login, sidebar, pages, modal forms."""
import re
import math
import os
import random
import sys
import threading
import time
import tkinter.font as tkfont
import traceback
import webbrowser
import tkinter as tk
from datetime import date, datetime
from tkinter import ttk, messagebox, filedialog
from types import SimpleNamespace as NS

import customtkinter as ctk

import automation
import catalog
import sketch
import symbiote
import export
import jobfetch

from translations import t, untr, set_lang, get_lang, tr_activity, install

install(ctk, messagebox)
_THEME = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "theme.json")
if os.path.exists(_THEME):  # soft palette for every default widget (scrollbars, switches, combo boxes...)
    ctk.set_default_color_theme(_THEME)

# ------------------------------------------------------------------ theme
PURPLE, PURPLE_H = "#0c8f82", "#0a7c71"  # main accent: deep teal
C = {  # (light, dark): deep ink-teal surfaces in dark mode, clean cool-white in light mode; soft text tones
    "bg": ("#f2f6f6", "#0c1517"), "sidebar": ("#ffffff", "#091113"), "card": ("#ffffff", "#121d20"),
    "table": ("#ffffff", "#121d20"), "stripe": ("#f6fafa", "#162226"), "header": ("#e9f0ef", "#1b2a2f"),
    "input": ("#f5f9f9", "#0d1719"), "text": ("#14262b", "#e6eeed"), "muted": ("#5f7679", "#8aa2a3"),
    "border": ("#dce6e6", "#22343a"), "hover": ("#e9f1f0", "#1a2a2e"), "nav_active": ("#dff4f0", "#103636"),
    "accent_text": ("#0a7a6e", "#5fe0cf"),
}
GREEN, YELLOW, RED, ORANGE = "#79d070", "#f0b94a", "#ef6a6a", "#f2924d"
STATUS_COLORS = {
    "green": {"Completed", "Passed", "Acquired", "Offer"},
    "yellow": {"Pending", "In Progress", "Learning", "Applied", "Planned", "Saved"},
    "red": {"Overdue", "Failed", "Rejected"},
    "orange": {"Not Started", "Interview"},
}
TAGS = {"green": GREEN, "yellow": YELLOW, "red": RED, "orange": ORANGE}
TAGS_LIGHT = {"green": "#2f7d22", "yellow": "#9a6a08", "red": "#c23b3b", "orange": "#b85a12"}  # darker, readable on white


def acc_text():
    """Accent color for text/numbers: brighter in dark mode, deeper in light mode (keeps contrast)."""
    return "#2fd0be" if ctk.get_appearance_mode() == "Dark" else "#0a7a6e"


def col(name):
    v = C[name]
    return v[1 if ctk.get_appearance_mode() == "Dark" else 0] if isinstance(v, tuple) else v


def font(size=13, bold=False):
    return ("Segoe UI", size, "bold" if bold else "normal")


def status_tag(text):
    for tag, names in STATUS_COLORS.items():
        if text in names:
            return tag
    return ""


def apply_tree_style():
    s = ttk.Style()
    s.theme_use("clam")
    s.layout("CB.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    s.configure("CB.Treeview", background=col("table"), fieldbackground=col("table"), foreground=col("text"),
                rowheight=40, borderwidth=0, font=font(11))
    s.configure("CB.Treeview.Heading", background=col("header"), foreground=col("muted"), relief="flat",
                font=font(10, True), padding=(10, 11))
    s.map("CB.Treeview", background=[("selected", PURPLE)], foreground=[("selected", "#ffffff")])
    s.map("CB.Treeview.Heading", background=[("active", col("header"))])


# ---------------------------------------------------------------- animation
ANIM = True


def set_anim(on):
    global ANIM
    ANIM = bool(on)


def ease(x):
    return 1 - (1 - x) ** 3


def clamp01(x):
    return max(0.0, min(1.0, x))


def tween(w, fn, ms=500):
    """Call fn(progress 0..1, eased) on widget w over `ms` milliseconds (instant when animations are off)."""
    if not ANIM:
        fn(1.0)
        return
    n = max(1, int(ms / 20))

    def step(i):
        try:
            if not w.winfo_exists():
                return
            fn(ease(i / n))
            if i < n:
                w.after(20, lambda: step(i + 1))
        except tk.TclError:
            pass
    step(0)


def grow(bar, value):
    """Animate a progress bar from its current value to `value`."""
    start = bar.get()
    tween(bar, lambda f: bar.set(start + (value - start) * f), 450)


def fresh_bar(bar, value):
    bar.set(0)
    grow(bar, value)


def count_up(label, value):
    label.configure(text="0")
    tween(label, lambda f: label.configure(text=str(round(value * f))), 700)


def hover_card(frame):
    """Purple border while the mouse is over a card."""
    def leave(e):
        x, y = frame.winfo_pointerxy()
        if not (frame.winfo_rootx() <= x < frame.winfo_rootx() + frame.winfo_width()
                and frame.winfo_rooty() <= y < frame.winfo_rooty() + frame.winfo_height()):
            frame.configure(border_color=C["border"])
    frame.bind("<Enter>", lambda e: frame.configure(border_color=PURPLE), add="+")
    frame.bind("<Leave>", leave, add="+")


def mix(c1, c2, t):
    """Blend two #rrggbb colors (t=0 -> c1, t=1 -> c2)."""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


class Dragon:
    """A huge black dragon drawn on a canvas: a smooth tapering body that follows a target, ribbed belly,
    dorsal blades, a bladed tail, a horned head with glowing eyes, and large bat wings that flap."""

    N, GAP, WING_AT = 44, 19, 6
    STEEL, EDGE, GLOW = "#2a3b3f", "#4a6468", "#ef4444"
    HEAD = [(36, 0), (31, -4), (21, -7), (12, -13), (2, -16), (-9, -14), (-17, -8), (-20, 0), (-17, 8), (-9, 14),
            (2, 16), (12, 13), (21, 7), (31, 4)]
    # wing outline in (along body toward head, outward) pixels: shoulder, wrist, four finger tips, body edge
    WING = [(4, 14), (-28, 92), (-70, 200), (-150, 182), (-215, 128), (-238, 52), (-150, 16)]

    def __init__(self, cv, bg, dark, w, h):
        self.cv, self.bg, self.t, self.ang = cv, bg, 0.0, 0.0
        N = self.N
        self.seg = [[w * .2 - i * self.GAP, h * .75] for i in range(N)]
        self.wings = [cv.create_polygon(*([0] * 20), fill="#070c0d", outline=self.EDGE, width=2) for _ in range(2)]
        self.arm = [cv.create_line(0, 0, 0, 0, fill=self.STEEL, width=5, capstyle="round") for _ in range(2)]
        self.fingers = [[cv.create_line(0, 0, 0, 0, fill=self.STEEL, width=3, capstyle="round") for _ in range(4)] for _ in range(2)]
        self.body = cv.create_polygon(*([0] * 12), fill="#060a0b", outline=self.EDGE, width=2, smooth=True)
        self.ridge = cv.create_polygon(*([0] * 12), fill="#11181a", outline="", smooth=True)
        self.rib_idx = list(range(4, N - 2, 2))
        self.ribs = [cv.create_line(0, 0, 0, 0, fill="#1b2426", width=2) for _ in self.rib_idx]
        self.spike_idx = list(range(3, N - 4, 2))
        self.spikes = [cv.create_polygon(0, 0, 0, 0, 0, 0, fill="#0a1012", outline=self.EDGE, width=1) for _ in self.spike_idx]
        self.blade = cv.create_polygon(*([0] * 10), fill="#060a0b", outline=self.EDGE, width=2)
        self.whisk = [cv.create_line(0, 0, 0, 0, 0, 0, fill="#3a4f53", width=3, smooth=True) for _ in range(2)]
        self.horns = [cv.create_polygon(*([0] * 12), fill="#0f1618", outline=self.EDGE, width=2, smooth=True) for _ in range(2)]
        self.cheeks = [cv.create_polygon(0, 0, 0, 0, 0, 0, fill="#0a1012", outline=self.EDGE) for _ in range(2)]
        self.head = cv.create_polygon(*([0] * 28), fill="#060a0b", outline=self.EDGE, width=2, smooth=True)
        self.brows = [cv.create_line(0, 0, 0, 0, fill=self.STEEL, width=4, capstyle="round") for _ in range(2)]
        self.nostrils = [cv.create_oval(0, 0, 1, 1, fill="#3b0d0d", outline="") for _ in range(2)]
        self.eye_glow = [cv.create_oval(0, 0, 1, 1, fill=mix(bg, self.GLOW, .35), outline="") for _ in range(2)]
        self.eyes = [cv.create_polygon(0, 0, 0, 0, 0, 0, 0, 0, fill="#ff3b30", outline="#fde047") for _ in range(2)]

    def radius(self, i):
        return 5 + 24 * (1 - i / self.N) ** .8

    @property
    def pos(self):
        return self.seg[0]

    def step(self, tx, ty):
        """Move the head toward (tx, ty) and drag the body behind it. Returns the head speed."""
        self.t += .033
        h = self.seg[0]
        vx, vy = (tx - h[0]) * .13, (ty - h[1]) * .13
        h[0] += vx
        h[1] += vy
        for i in range(1, self.N):
            a, b = self.seg[i - 1], self.seg[i]
            dx, dy = a[0] - b[0], a[1] - b[1]
            d = math.hypot(dx, dy) or 1
            if d > self.GAP:
                b[0] += dx / d * (d - self.GAP)
                b[1] += dy / d * (d - self.GAP)
        speed = math.hypot(vx, vy)
        tgt = math.atan2(h[1] - self.seg[3][1], h[0] - self.seg[3][0])
        self.ang += ((tgt - self.ang + math.pi) % (2 * math.pi) - math.pi) * .22
        return speed

    def draw(self, speed):
        cv, N, t = self.cv, self.N, self.t
        amp = min(11.0, 3 + speed * .5)
        P = []
        for i, (x, y) in enumerate(self.seg):
            a, b = self.seg[max(i - 1, 0)], self.seg[min(i + 1, N - 1)]
            dx, dy = a[0] - b[0], a[1] - b[1]
            d = math.hypot(dx, dy) or 1
            off = math.sin(t * 4.2 - i * .5) * amp * min(1.0, i / 6)
            P.append((x - dy / d * off, y + dx / d * off, dx / d, dy / d))
        # ---- wings (drawn under the body): finger tips flap with a slight delay for a living look
        x, y, ux, uy = P[self.WING_AT]
        nx, ny = -uy, ux
        K = .95
        fl = lambda k: .28 + .72 * (.5 + .5 * math.sin(t * 3.4 - k * .45))
        sh = self.WING[0]
        f = [1.0, .8 + .2 * math.sin(t * 3.4)] + [fl(k) for k in range(4)] + [1.0]
        pts = [(a, b * ff) for (a, b), ff in zip(self.WING, f)]
        poly = [pts[0], pts[1]]
        for k in range(2, 6):
            if k > 2:  # scalloped edge between finger tips
                mid = ((pts[k - 1][0] + pts[k][0]) / 2, (pts[k - 1][1] + pts[k][1]) / 2)
                poly.append((mid[0] + (sh[0] - mid[0]) * .3, mid[1] + (sh[1] * f[k] - mid[1]) * .3))
            poly.append(pts[k])
        poly.append(pts[6])
        for j, sg in enumerate((-1, 1)):
            w_ = lambda a, b: (x + ux * a * K + nx * sg * b * K, y + uy * a * K + ny * sg * b * K)
            cv.coords(self.wings[j], *[c for a, b in poly for c in w_(a, b)])
            cv.coords(self.arm[j], *w_(*pts[0]), *w_(*pts[1]))
            for k in range(4):
                cv.coords(self.fingers[j][k], *w_(*pts[1]), *w_(*pts[2 + k]))
        # ---- smooth silhouette of the body + a lighter ridge down the back
        L, R, L2, R2 = [], [], [], []
        for i in range(N):
            bx, by, bux, buy = P[i]
            r, bnx, bny = self.radius(i), -P[i][3], P[i][2]
            L += [bx + bnx * r, by + bny * r]
            R = [bx - bnx * r, by - bny * r] + R
            L2 += [bx + bnx * r * .4, by + bny * r * .4]
            R2 = [bx - bnx * r * .4, by - bny * r * .4] + R2
        cv.coords(self.body, *(L + R))
        cv.coords(self.ridge, *(L2[:-2] + R2[2:]))
        for k, i in enumerate(self.rib_idx):  # belly plates
            bx, by, bux, buy = P[i]
            r = self.radius(i) * .92
            cv.coords(self.ribs[k], bx - buy * r, by + bux * r, bx + buy * r, by - bux * r)
        for k, i in enumerate(self.spike_idx):  # dorsal blades, alternating sides
            bx, by, bux, buy = P[i]
            r = self.radius(i)
            side = 1 if k % 2 == 0 else -1
            bnx, bny = -buy * side, bux * side
            Ls = 12 + r * .9
            cv.coords(self.spikes[k], bx - bux * 7 + bnx * (r - 3), by - buy * 7 + bny * (r - 3),
                      bx + bux * 5 + bnx * (r - 3), by + buy * 5 + bny * (r - 3),
                      bx - bux * 6 + bnx * (r + Ls), by - buy * 6 + bny * (r + Ls))
        # ---- tail blade
        tx_, ty_, tux, tuy = P[N - 1]
        tnx, tny = -tuy, tux
        cv.coords(self.blade, *(c for a, b in ((0, 5), (-16, 14), (-40, 0), (-16, -14), (0, -5))
                                for c in (tx_ + tux * a + tnx * b, ty_ + tuy * a + tny * b)))
        # ---- head
        hx, hy = self.seg[0]
        ca, sa = math.cos(self.ang), math.sin(self.ang)
        S = 2.3
        rot = lambda lx, ly: (hx + (lx * ca - ly * sa) * S, hy + (lx * sa + ly * ca) * S)
        cv.coords(self.head, *[c for pt in self.HEAD for c in rot(*pt)])
        for j, sg in enumerate((-1, 1)):
            cv.coords(self.horns[j], *rot(0, 10 * sg), *rot(-14, 17 * sg), *rot(-34, 21 * sg), *rot(-54, 13 * sg),
                      *rot(-34, 13 * sg), *rot(-14, 8 * sg))
            cv.coords(self.cheeks[j], *rot(-6, 14 * sg), *rot(-20, 26 * sg), *rot(0, 17 * sg))
            cv.coords(self.whisk[j], *rot(30, 4 * sg), *rot(46, 18 * sg), *rot(66, 12 * sg))
            cv.coords(self.brows[j], *rot(16, 9 * sg), *rot(4, 14 * sg))
            nx_, ny_ = rot(32, 2 * sg)
            cv.coords(self.nostrils[j], nx_ - 2, ny_ - 2, nx_ + 2, ny_ + 2)
            ex, ey = rot(8, 8 * sg)
            cv.coords(self.eye_glow[j], ex - 12, ey - 12, ex + 12, ey + 12)
            cv.coords(self.eyes[j], *rot(2, 8 * sg), *rot(8, 5.5 * sg), *rot(14, 8 * sg), *rot(8, 10.5 * sg))
        for item in (self.head, *self.cheeks, *self.brows, *self.nostrils, *self.eye_glow, *self.eyes):
            cv.tag_raise(item)


class ParticleField:
    """Login background: a drifting network of particles joined by thin lines, plus a dragon that follows the
    mouse (and circles around it when the mouse rests). With welcome=True the screen first shows the
    "Let's Get Started" capsule with its sketch lines and hand; clicking it reveals the login card."""

    LINK = 120

    def __init__(self, app, cv, card, welcome=False, on_open=None):
        self.app, self.cv, self.card, self.on_open = app, cv, card, on_open
        self.mx = self.my = None
        self.lm = None
        self.idle, self.orbit, self.t, self.lap = 0, 0.0, 0.0, None
        self.px = self.py = 0.0
        self.intro = 0.0
        self.parts, self.links, self.dragon = [], [], None
        self.hero, self.hero_txt, self.welcome = None, [], welcome
        self.sym = None
        self.tfx = None
        self.credit = None
        self.card_on = not welcome
        self.sc = ui_scale(cv)
        app.bind("<Motion>", self.on_motion)
        cv.bind("<Leave>", lambda e: setattr(self, "mx", None) if self.hero is not None else None)
        cv.after(120, self.start)

    def on_motion(self, e):
        try:
            self.mx, self.my = e.x_root - self.cv.winfo_rootx(), e.y_root - self.cv.winfo_rooty()
        except tk.TclError:
            pass

    def start(self):
        try:
            cv = self.cv
            w, h = max(cv.winfo_width(), 900), max(cv.winfo_height(), 600)
            dark = ctk.get_appearance_mode() == "Dark"
            self.bg = col("bg")
            self.dark = dark
            self.dot, self.line = ("#5fe0cf", "#1f8f86") if dark else ("#2aa89a", "#7cc9c1")
            self.links = [cv.create_line(0, 0, 0, 0, state="hidden") for _ in range(220)]
            n = min(90, max(40, int(w * h / 15000)))
            for _ in range(n):
                r = random.uniform(1.6, 3.2)
                x, y = random.uniform(0, w), random.uniform(0, h)
                item = cv.create_oval(x - r, y - r, x + r, y + r, fill=self.dot, outline="")
                self.parts.append([x, y, random.uniform(-.45, .45), random.uniform(-.4, .4), r, item])
            self.dragon = Dragon(cv, self.bg, dark, w, h)
            if self.welcome:
                self.sym = symbiote.Symbiote(cv, self.bg, dark, self.sc, anim=lambda: ANIM)
                self.hero = sketch.SketchArt(cv, "hero", t("Let's Get Started"), self.open_hero, bg=self.bg, dark=dark,
                                             accent=PURPLE, art=True, font_size=18, scale=self.sc, anim=lambda: ANIM,
                                             reach=70, radius=200)
                self.build_hero_text(w)
            self.tick()
        except tk.TclError:
            pass

    @property
    def hero_active(self):
        return self.hero is not None

    def open_hero(self):
        if self.hero is not None:
            self.hero.close()

    def target(self, w, h):
        """Where the dragon head should go: the mouse, an orbit around a resting mouse, or a lazy wander."""
        self.t += .033
        if self.mx is None:
            return w / 2 + math.cos(self.t * .7) * w * .32, h / 2 + math.sin(self.t * 1.1) * h * .3
        if self.hero is not None:  # welcome screen: circle around the pointer at a distance so the new effects stay visible
            self.orbit += .016
            return self.mx + math.cos(self.orbit) * 250 * self.sc, self.my + math.sin(self.orbit) * 175 * self.sc
        if self.lm is not None and math.hypot(self.mx - self.lm[0], self.my - self.lm[1]) < 1.5:
            self.idle += 1
        else:
            self.idle = 0
        self.lm = (self.mx, self.my)
        if self.idle > 25:  # mouse at rest: circle around it
            self.orbit += .07
            return self.mx + math.cos(self.orbit) * 70, self.my + math.sin(self.orbit) * 45
        return self.mx, self.my

    def avoid_card(self, x, y):
        """Over the login card (or the welcome capsule) the dragon would hide behind it, so it circles it instead."""
        cv, m = self.cv, 95
        W, H = cv.winfo_width(), cv.winfo_height()
        if self.card_on:
            c = self.card
            cx = c.winfo_rootx() - cv.winfo_rootx() + c.winfo_width() / 2
            cy = c.winfo_rooty() - cv.winfo_rooty() + c.winfo_height() / 2
            hw, hh = c.winfo_width() / 2 + m, c.winfo_height() / 2 + m
        else:
            cx, cy, hw, hh = W / 2, H * .54 + 30 * self.sc, 330 * self.sc, 230 * self.sc
        if abs(x - cx) < hw and abs(y - cy) < hh:
            A = min(hw * 1.5, max(W / 2 - 150, hw + 20))  # an ellipse that clears it, kept inside the window
            B = min(hh * 1.5, max(H / 2 - 120, hh + 10))
            if self.lap is None:
                self.lap = math.atan2((y - cy) / B, (x - cx) / A)
            self.lap += .035
            return cx + A * math.cos(self.lap), cy + B * math.sin(self.lap)
        self.lap = None
        return x, y

    def finish_hero(self):
        self.cv.delete("hero")
        self.cv.delete("tfx")
        self.tfx = None
        self.credit = None
        if self.sym is not None:
            self.sym.destroy()
            self.sym = None
        self.hero, self.hero_txt, self.welcome = None, [], False
        self.card_on = True
        self.intro = 0.0
        self.card.place(relx=0.5, rely=0.5, anchor="center", y=55)
        if self.on_open:
            self.on_open()

    def build_hero_text(self, W):
        """Eyebrow, headline and a short pitch (what it is, what you get, why choose it), wrapped into lines.
        Every line is registered with TextFX so the letter edges react to the mouse."""
        cv, sc = self.cv, self.sc
        px = {"eyebrow": 13, "head": 52, "body": 17, "tag": 17}
        fonts = {"eyebrow": ("Segoe UI", -round(13 * sc), "bold"), "head": ("Segoe UI", -round(52 * sc), "bold"),
                 "body": ("Segoe UI", -round(17 * sc)), "tag": ("Segoe UI", -round(17 * sc), "bold")}
        measure = tkfont.Font(family="Segoe UI", size=-round(17 * sc))
        maxw = min(780 * sc, W * .8)
        paras = [t("CareerBridge turns “what should I learn?” into a clear plan: pick a career path, follow its roadmap step by "
                   "step, and test your level along the way."),
                 t("Track every skill, project and job in one private place on your own computer, so you always know your "
                   "next step and finish what you start.")]
        entries = [dict(role="eyebrow", text="C A R E E R B R I D G E", k="f", v=.085, delay=0.0),
                   dict(role="head", text=t("Build Your Future"), k="f", v=.155, delay=.15)]
        n = 0
        for pi, para in enumerate(paras):
            cur = ""
            for word in para.split():
                test = (cur + " " + word).strip()
                if measure.measure(test) <= maxw or not cur:
                    cur = test
                else:
                    entries.append(dict(role="body", text=cur, k="b", i=n, para=pi, delay=.3 + .08 * n))
                    n += 1
                    cur = word
            entries.append(dict(role="body", text=cur, k="b", i=n, para=pi, delay=.3 + .08 * n))
            n += 1
        entries.append(dict(role="tag", text=t("Private. Offline. Yours."), k="t", i=n, delay=.3 + .08 * n))
        self.tfx = symbiote.TextFX(cv, self.bg, self.dark, sc, anim=lambda: ANIM)
        for e in entries:
            e["item"] = cv.create_text(0, 0, text=e["text"], font=fonts[e["role"]], fill=self.bg, tags=("hero",))
            self.tfx.add(e["item"], e["text"], px[e["role"]] * sc, e["role"] in ("head", "eyebrow", "tag"))
        # author credit in the bottom-left corner: monogram, small caption and the name
        self.credit = dict(ring=cv.create_oval(0, 0, 1, 1, outline=self.bg, width=max(2, round(2 * sc)), tags=("hero",)),
                           mono=cv.create_text(0, 0, text="AY", font=("Segoe UI", -round(15 * sc), "bold"), fill=self.bg, tags=("hero",)),
                           label=cv.create_text(0, 0, text=t("DESIGNED & BUILT BY"), anchor="w", fill=self.bg,
                                                font=("Segoe UI", -round(11 * sc), "bold"), tags=("hero",)),
                           name=cv.create_text(0, 0, text="Abdelrahman Yasser", anchor="w", fill=self.bg,
                                               font=("Segoe UI", -round(24 * sc), "bold"), tags=("hero",)))
        self.tfx.add(self.credit["name"], "Abdelrahman Yasser", 24 * sc, True)
        self.tfx.add(self.credit["label"], t("DESIGNED & BUILT BY"), 11 * sc, True)
        self.tfx.finish()
        self.hero_txt = entries

    def draw_hero(self, W, H):
        hero, sc, cv = self.hero, self.sc, self.cv
        py = H * .54  # the button sits in the middle of the screen, well below the text
        hero.layout(W / 2, py, 300 * sc, 64 * sc, min(150, H * .20), 1.15, 165)
        hero.update()
        t0 = time.perf_counter() - hero.t0 if ANIM else 99
        fade = hero.fade
        ls = max(20 * sc, min(27 * sc, H * .034))
        txt, mut = (C["text"][1], C["muted"][1]) if self.dark else (C["text"][0], C["muted"][0])
        teal = "#5fe0cf" if self.dark else "#0a7a6e"
        colors = {"eyebrow": teal, "head": txt, "body": mix(txt, mut, .4), "tag": teal}
        for e in self.hero_txt:
            if e["k"] == "f":
                y = H * e["v"]
            elif e["k"] == "b":
                y = H * .235 + e["i"] * ls + e["para"] * ls * .55
            else:
                y = H * .235 + e["i"] * ls + ls * 1.25
            a = ease(clamp01((t0 - e["delay"]) / .7)) * fade
            cv.coords(e["item"], W / 2, y - (1 - a) * 10)
            cv.itemconfigure(e["item"], fill=mix(self.bg, colors[e["role"]], a))
        if self.credit is not None:
            c = self.credit
            a = ease(clamp01((t0 - 1.1) / .9)) * fade
            x0, yb, d = 58 * sc - (1 - a) * 16 * sc, H - 92 * sc, 46 * sc
            cv.coords(c["ring"], x0, yb - d / 2, x0 + d, yb + d / 2)
            cv.itemconfigure(c["ring"], outline=mix(self.bg, teal, a))
            cv.coords(c["mono"], x0 + d / 2, yb)
            cv.itemconfigure(c["mono"], fill=mix(self.bg, teal, a))
            cv.coords(c["label"], x0 + d + 16 * sc, yb - 13 * sc)
            cv.itemconfigure(c["label"], fill=mix(self.bg, mut, a))
            cv.coords(c["name"], x0 + d + 16 * sc, yb + 9 * sc)
            cv.itemconfigure(c["name"], fill=mix(self.bg, txt, a))
        if self.tfx is not None:
            self.tfx.update(self.mx, self.my, fade)
            cv.tag_raise("tfx")
        if hero.closed:
            self.finish_hero()

    def tick(self):
        try:
            cv = self.cv
            if not cv.winfo_exists():
                return
            w, h = max(cv.winfo_width(), 1), max(cv.winfo_height(), 1)
            tx, ty = self.avoid_card(*self.target(w, h))
            speed = self.dragon.step(tx, ty)
            hx, hy = self.dragon.pos
            for p in self.parts:
                if ANIM:
                    p[0] += p[2]
                    p[1] += p[3]
                if p[0] < 0 or p[0] > w:
                    p[2] = -p[2]
                if p[1] < 0 or p[1] > h:
                    p[3] = -p[3]
                dx, dy = p[0] - hx, p[1] - hy  # the dragon pushes nearby dots away
                d = math.hypot(dx, dy) or 1
                if d < 170:
                    push = (170 - d) / 170 * 2.6
                    p[0] += dx / d * push
                    p[1] += dy / d * push
                cv.coords(p[5], p[0] - p[4], p[1] - p[4], p[0] + p[4], p[1] + p[4])
            k, parts, L2 = 0, self.parts, self.LINK ** 2
            for i in range(len(parts)):
                a = parts[i]
                for j in range(i + 1, len(parts)):
                    b = parts[j]
                    dx, dy = a[0] - b[0], a[1] - b[1]
                    d2 = dx * dx + dy * dy
                    if d2 < L2 and k < len(self.links):
                        cv.coords(self.links[k], a[0], a[1], b[0], b[1])
                        cv.itemconfigure(self.links[k], state="normal", fill=mix(self.bg, self.line, (1 - d2 / L2) * .75))
                        k += 1
            for j in range(k, len(self.links)):
                cv.itemconfigure(self.links[j], state="hidden")
            self.dragon.draw(speed)
            if self.sym is not None:
                self.sym.update(w, h, self.mx, self.my, self.hero.fade if self.hero is not None else 1.0)
                cv.tag_raise("sym")
            if self.hero is not None:
                self.draw_hero(w, h)
                cv.tag_raise("hero")
            if self.card_on:
                mx, my = (self.mx, self.my) if self.mx is not None else (w / 2, h / 2)
                self.px += (-(mx - w / 2) / w * 22 - self.px) * .08
                self.py += (-(my - h / 2) / h * 16 - self.py) * .08
                self.intro = min(1.0, self.intro + .045)
                self.card.place_configure(x=int(self.px), y=int(self.py + (1 - ease(self.intro)) * 55))
            cv.after(33, self.tick)
        except tk.TclError:
            pass


# ------------------------------------------------------------- page config
def fld(key, label, type="text", options=None, req=False, default=None, rng=None):
    return NS(key=key, label=label, type=type, options=options, req=req, default=default, rng=rng)


CATEGORIES = ["Software Development", "Data & AI", "Cybersecurity", "Networking", "Design & UX",
              "Cloud & DevOps", "Other"]
LEVELS = ["Beginner", "Intermediate", "Advanced", "Expert"]
STATUS3 = ["Planned", "In Progress", "Completed"]
TODAY = lambda app=None: date.today().isoformat()
PATHS_OF = lambda app: app.db.names("career_paths", app.user["id"])

PAGES = {
    "paths": dict(title="Career Paths", desc="Explore and manage your career paths", table="career_paths",
                  add="Add Path", status="status",
                  cols=[("Path Name", "name", 220), ("Category", "category", 150), ("Difficulty", "difficulty", 100),
                        ("Duration", "duration", 100), ("Required Skills", "required_skills", 260), ("Status", "status", 110)],
                  autofill=catalog.path_autofill,
                  fields=[fld("name", "Path Name", "ecombo", lambda app: [r["title"] for r in catalog.ROADMAPS], req=True),
                          fld("category", "Category", "ecombo", CATEGORIES),
                          fld("difficulty", "Difficulty", "combo", ["Beginner", "Intermediate", "Advanced"]),
                          fld("duration", "Duration (e.g. 6 months)"), fld("required_skills", "Required Skills"),
                          fld("status", "Status", "combo", STATUS3), fld("description", "Description", "long")]),
    "skills": dict(title="Skills", desc="Track the skills you are building", table="skills",
                   add="Add Skill", status="status",
                   cols=[("Skill Name", "name", 200), ("Category", "category", 150), ("Level", "level", 100),
                         ("Proficiency", "proficiency", 100), ("Related Career Path", "career_path", 200), ("Status", "status", 110)],
                   autofill=catalog.skill_autofill,
                   fields=[fld("name", "Skill Name", "ecombo", lambda app: catalog.SKILL_NAMES, req=True),
                           fld("category", "Category", "ecombo", CATEGORIES),
                           fld("level", "Level", "combo", LEVELS),
                           fld("proficiency", "Proficiency (0-100)", "int", rng=(0, 100), default="0"),
                           fld("career_path", "Related Career Path", "ecombo", PATHS_OF),
                           fld("status", "Learning Status", "combo", ["Not Started", "Learning", "Acquired"])]),
    "roadmaps": dict(title="Learning Roadmaps", desc="Plan and follow your learning journey", table="roadmaps",
                     add="Add Roadmap", status="status", tasks=True,
                     cols=[("Roadmap Name", "name", 230), ("Career Path", "career_path", 190), ("Start Date", "start_date", 100),
                           ("Due Date", "due_date", 100), ("Progress", "progress", 90), ("Status", "status", 110)],
                     autofill=catalog.roadmap_autofill,
                     fields=[fld("name", "Roadmap Name", "ecombo", lambda app: [r["title"] for r in catalog.ROADMAPS], req=True), fld("career_path", "Career Path", "ecombo", PATHS_OF),
                             fld("start_date", "Start Date", "date", default=TODAY),
                             fld("due_date", "Due Date", "date"),
                             fld("progress", "Progress % (auto when tasks exist)", "int", rng=(0, 100), default="0"),
                             fld("status", "Status", "combo", ["Pending", "In Progress", "Completed"])]),
    "assessments": dict(title="Assessments", desc="Record your tests and results", table="assessments", quiz=True,
                        add="Add Assessment", status="result",
                        cols=[("Assessment Name", "name", 230), ("Category", "category", 190), ("Questions", "questions", 90),
                              ("Score", "score", 80), ("Result", "result", 100), ("Date", "date", 110)],
                        fields=[fld("name", "Assessment Name", req=True), fld("category", "Category", "ecombo", CATEGORIES),
                                fld("questions", "Number of Questions", "int", default="0"),
                                fld("score", "Score (0-100)", "float", rng=(0, 100)),
                                fld("result", "Result", "combo", ["Passed", "Failed", "Pending"]),
                                fld("date", "Date", "date", default=TODAY)]),
    "jobs": dict(title="Jobs", desc="Save and track job opportunities", table="jobs", jobsearch=True,
                 add="Add Job", status="status",
                 cols=[("Job Title", "title", 210), ("Company", "company", 160), ("Location", "location", 140),
                       ("Salary", "salary", 110), ("Job Type", "job_type", 100), ("Application Status", "status", 130)],
                 fields=[fld("title", "Job Title", req=True), fld("company", "Company", req=True), fld("location", "Location"),
                         fld("salary", "Salary"),
                         fld("job_type", "Job Type", "combo", ["Full-time", "Part-time", "Internship", "Contract", "Remote"]),
                         fld("status", "Application Status", "combo", ["Saved", "Applied", "Interview", "Offer", "Rejected"]),
                         fld("posted_date", "Posted Date", "date", default=TODAY), fld("link", "Job Link")]),
    "portfolio": dict(title="Portfolio", desc="Showcase your projects", table="portfolio", ideas=True,
                      add="Add Project", status="status",
                      cols=[("Project Name", "name", 190), ("Description", "description", 250), ("Skills", "skills", 170),
                            ("Project Link", "link", 170), ("Date", "date", 100), ("Status", "status", 100)],
                      fields=[fld("name", "Project Name", req=True), fld("description", "Description", "long"),
                              fld("skills", "Skills Used"), fld("link", "Project Link"),
                              fld("date", "Date", "date", default=TODAY), fld("status", "Status", "combo", STATUS3)]),
    "salary": dict(title="Salary Insights", desc="Compare salaries by role, location and experience", table="salaries",
                   add="Add Salary", status=None, chart=True,
                   cols=[("Job Title", "job_title", 220), ("Location", "location", 160), ("Experience Level", "experience", 130),
                         ("Minimum Salary", "min_salary", 120), ("Average Salary", "avg_salary", 120), ("Maximum Salary", "max_salary", 120)],
                   fields=[fld("job_title", "Job Title", req=True), fld("location", "Country / Location"),
                           fld("experience", "Experience Level", "combo", ["Entry", "Mid", "Senior", "Lead"]),
                           fld("min_salary", "Minimum Salary", "int"), fld("avg_salary", "Average Salary", "int"),
                           fld("max_salary", "Maximum Salary", "int")]),
}
NAV = [("dashboard", "Dashboard", "📊"), ("paths", "Career Paths", "🧭"), ("skills", "Skills", "🛠"), ("learn", "Learn a Skill", "🎓"),
       ("roadmaps", "Learning Roadmaps", "🗺"), ("assessments", "Assessments", "📝"), ("jobs", "Jobs", "💼"),
       ("portfolio", "Portfolio", "📁"), ("salary", "Salary Insights", "💰"), ("reports", "Reports", "📈")]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def fmt(key, v):
    if v is None or v == "":
        return "-" if key == "score" else ""
    if key in ("proficiency", "progress"):
        return f"{v}%"
    if key == "score":
        return f"{v:g}"
    if key in ("min_salary", "avg_salary", "max_salary"):
        return f"{int(v):,}"
    return str(v).replace("\n", " ")


TRANS_COLS = {"status", "result", "level", "category", "difficulty", "job_type", "experience"}


def disp(key, v):
    s = fmt(key, v)
    return t(s) if key in TRANS_COLS else s


def run_export(app, title, headers, pdf_headers, data):
    path = filedialog.asksaveasfilename(parent=app, defaultextension=".csv", initialfile=title.replace(" ", "_"),
                                        filetypes=[("CSV (Excel)", "*.csv"), ("PDF", "*.pdf")])
    if not path:
        return
    try:
        if path.lower().endswith(".pdf"):
            export.write_pdf(path, title, pdf_headers, data)
        else:
            export.write_csv(path, headers, data)
    except ImportError:
        return messagebox.showerror("Error", "PDF export needs the 'reportlab' package. Run:  pip install reportlab", parent=app)
    except Exception as e:
        return messagebox.showerror("Error", t("Could not save:") + "\n" + str(e), parent=app)
    messagebox.showinfo("Export", "Export saved successfully.", parent=app)


def tint(color, a=.16):
    """A soft background tone of `color` that works in both light and dark mode."""
    return (mix(C["card"][0], color, a), mix(C["card"][1], color, a * 1.4))


def center(win, w, h):
    win.update_idletasks()
    x = win.winfo_toplevel().winfo_rootx() + (win.winfo_toplevel().winfo_width() - w) // 2
    y = win.winfo_toplevel().winfo_rooty() + (win.winfo_toplevel().winfo_height() - h) // 2
    win.geometry(f"{w}x{h}+{max(x, 0)}+{max(y, 0)}")
    try:
        win.minsize(w, h)
    except tk.TclError:
        pass


def primary_btn(parent, text, command, width=None, height=40):
    kw = {"width": width} if width else {}
    return ctk.CTkButton(parent, text=text, command=command, height=height, corner_radius=10, fg_color=PURPLE,
                         hover_color=PURPLE_H, text_color="#ffffff", text_color_disabled="#ffffff", font=font(13, True), **kw)


def ghost_btn(parent, text, command, width=90, color=None):
    return ctk.CTkButton(parent, text=text, command=command, width=width, height=40, corner_radius=10,
                         fg_color=C["card"], hover_color=C["hover"], border_width=1, border_color=C["border"],
                         text_color=color or C["text"], font=font(13))


def ui_scale(widget):
    """Windows display scaling (125%, 150%...) so canvas drawings match the size of the CustomTkinter widgets."""
    try:
        return float(ctk.ScalingTracker.get_widget_scaling(widget)) or 1.0
    except Exception:
        return 1.0


def cap_btn(parent, text, command, bg="card", art=False, width=None, height=64, pill=None, line=70, hand=.75,
            font_size=14, point=165.0, margin=26, avatar=None, subtext=None):
    """Black capsule button with the symbiote edge (goo, tendrils, web) and a white glint that follows the pointer.
    The pill is sized from the text. art=True adds the pen lines and the cartoon hand."""
    sc = ui_scale(parent)
    txt = t(text)
    if pill is None:
        try:
            tw = tkfont.Font(family="Segoe UI", size=-max(10, round(font_size * sc * 1.1)), weight="bold").measure(txt) / sc
        except tk.TclError:
            tw = len(txt) * 9
        pill = (max(124, tw + 56), 40)
    width = width or (pill[0] + 2 * margin)
    return sketch.CapsuleButton(parent, txt, command, bg=col(bg), dark=ctk.get_appearance_mode() == "Dark",
                                accent=PURPLE, art=art, width=width, height=height, pill=pill, line=line, hand=hand,
                                font_size=font_size, scale=sc, anim=lambda: ANIM, point=point, margin=margin,
                                avatar=avatar, subtext=subtext)


def entry(parent, **kw):
    return ctk.CTkEntry(parent, height=38, corner_radius=8, fg_color=C["input"], border_color=C["border"],
                        text_color=C["text"], font=font(13), **kw)


def page_header(parent, title, desc):
    f = ctk.CTkFrame(parent, fg_color="transparent")
    f.pack(fill="x", padx=32, pady=(28, 14))
    left = ctk.CTkFrame(f, fg_color="transparent")
    left.pack(side="left")
    ctk.CTkLabel(left, text=title, font=font(26, True), text_color=C["text"]).pack(anchor="w")
    ctk.CTkLabel(left, text=desc, font=font(13), text_color=C["muted"]).pack(anchor="w")
    return f


def card_frame(parent, **kw):
    return ctk.CTkFrame(parent, fg_color=C["card"], corner_radius=14, border_width=1, border_color=C["border"], **kw)


# ----------------------------------------------------------- modal dialogs
class FormDialog(ctk.CTkToplevel):
    """Small modal window for add / edit."""

    def __init__(self, app, title, fields, values, on_save, autofill=None):
        super().__init__(app)
        self.app, self.fields, self.on_save, self.widgets = app, fields, on_save, {}
        self.autofill = autofill
        self.title(title)
        self.resizable(False, False)
        self.configure(fg_color=C["card"])
        h = min(740, 170 + sum(130 if f.type == "long" else 76 for f in fields))
        center(app, 470, h)
        self.transient(app)
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=24, pady=(18, 4))
        ctk.CTkLabel(head, text=title, font=font(19, True), text_color=C["text"]).pack(side="left")
        ctk.CTkButton(head, text="✕", width=32, height=32, fg_color="transparent", hover_color=C["hover"],
                      text_color=C["muted"], command=self.destroy).pack(side="right")
        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=14)
        values = values or {}
        for f in fields:
            ctk.CTkLabel(body, text=t(f.label) + (" *" if f.req else ""), font=font(12, True),
                         text_color=C["muted"]).pack(anchor="w", padx=10, pady=(8, 2))
            v = values.get(f.key)
            if v is None and f.default is not None:
                v = f.default(app) if callable(f.default) else f.default
            if f.type in ("combo", "ecombo"):
                opts = [t(o) for o in (f.options(app) if callable(f.options) else f.options)]
                w = ctk.CTkComboBox(body, values=opts or [""], height=38, corner_radius=8, fg_color=C["input"],
                                    border_color=C["border"], button_color=PURPLE, button_hover_color=PURPLE_H,
                                    text_color=C["text"], font=font(13),
                                    state="readonly" if f.type == "combo" else "normal",
                                    command=(lambda v: self.fill(untr(v))) if (autofill and f.key == "name") else None)
                w.set(t(str(v)) if v not in (None, "") else (opts[0] if f.type == "combo" and opts else ""))
            elif f.type == "long":
                w = ctk.CTkTextbox(body, height=80, corner_radius=8, fg_color=C["input"], border_width=2,
                                   border_color=C["border"], text_color=C["text"], font=font(13))
                if v:
                    w.insert("1.0", str(v))
            else:
                w = entry(body, placeholder_text="YYYY-MM-DD" if f.type == "date" else "")
                if v not in (None, ""):
                    w.insert(0, str(v))
            w.pack(fill="x", padx=10)
            self.widgets[f.key] = w
        foot = ctk.CTkFrame(self, fg_color="transparent")
        foot.pack(fill="x", padx=24, pady=16)
        cap_btn(foot, "Save", self.save, bg="card", margin=16).pack(side="right")
        ghost_btn(foot, "Cancel", self.destroy, width=110).pack(side="right", padx=8)
        self.after(150, self._focus)

    def fill(self, name):
        data = self.autofill(name) if self.autofill else None
        for k, v in (data or {}).items():
            w, f = self.widgets.get(k), next((x for x in self.fields if x.key == k), None)
            if w is None or f is None:
                continue
            if f.type in ("combo", "ecombo"):
                w.set(t(str(v)))
            elif f.type == "long":
                w.delete("1.0", "end")
                w.insert("1.0", str(v))
            else:
                w.delete(0, "end")
                w.insert(0, str(v))

    def _focus(self):
        try:
            self.lift()
            self.grab_set()
            self.focus_force()
        except tk.TclError:
            pass

    def collect(self):
        data = {}
        for f in self.fields:
            w = self.widgets[f.key]
            raw = (w.get("1.0", "end") if f.type == "long" else w.get()).strip()
            if f.type in ("combo", "ecombo"):
                raw = untr(raw)
            if f.req and not raw:
                raise ValueError(t("'{}' is required.").format(t(f.label)))
            if f.type in ("int", "float"):
                if raw == "":
                    val = None if f.type == "float" else 0
                else:
                    try:
                        val = int(raw) if f.type == "int" else float(raw)
                    except ValueError:
                        raise ValueError(t("'{}' must be a number.").format(t(f.label)))
                if val is not None and f.rng and not f.rng[0] <= val <= f.rng[1]:
                    raise ValueError(t("'{}' must be between {} and {}.").format(t(f.label), f.rng[0], f.rng[1]))
                if val is not None and val < 0:
                    raise ValueError(t("'{}' cannot be negative.").format(t(f.label)))
            elif f.type == "date":
                val = raw
                if raw:
                    try:
                        datetime.strptime(raw, "%Y-%m-%d")
                    except ValueError:
                        raise ValueError(t("'{}' must be a valid date: YYYY-MM-DD.").format(t(f.label)))
            else:
                val = raw
            data[f.key] = val
        return data

    def save(self):
        try:
            data = self.collect()
            self.on_save(data)
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e), parent=self)
            return
        except Exception as e:  # database / unexpected
            messagebox.showerror("Error", t("Could not save:") + "\n" + str(e), parent=self)
            return
        self.destroy()
        messagebox.showinfo("Saved", "Saved successfully.", parent=self.app)


class DetailsDialog(ctk.CTkToplevel):
    def __init__(self, app, title, fields, row):
        super().__init__(app)
        self.title(title)
        self.configure(fg_color=C["card"])
        center(app, 470, min(640, 140 + len(fields) * 60))
        self.transient(app)
        ctk.CTkLabel(self, text=title, font=font(19, True), text_color=C["text"]).pack(anchor="w", padx=24, pady=(18, 6))
        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=14)
        for f in fields:
            ctk.CTkLabel(body, text=f.label, font=font(12, True), text_color=C["muted"]).pack(anchor="w", padx=10, pady=(8, 0))
            ctk.CTkLabel(body, text=disp(f.key, row[f.key]) or "-", font=font(13), text_color=C["text"],
                         wraplength=380, justify="left").pack(anchor="w", padx=10)
        ghost_btn(self, "Close", self.destroy, width=110).pack(pady=14)
        self.after(150, lambda: (self.lift(), self.focus_force()))


class TasksDialog(ctk.CTkToplevel):
    """Manage roadmap tasks: add, tick as completed, delete."""

    def __init__(self, app, rid, name, on_change):
        super().__init__(app)
        self.app, self.rid, self.on_change = app, rid, on_change
        self.title(f"Tasks - {name}")
        self.configure(fg_color=C["card"])
        center(app, 500, 560)
        self.transient(app)
        ctk.CTkLabel(self, text=t("Tasks") + f": {name}", font=font(19, True), text_color=C["text"]).pack(anchor="w", padx=24, pady=(18, 2))
        ctk.CTkLabel(self, text="Tick a task when it is completed. Progress updates automatically.",
                     font=font(12), text_color=C["muted"]).pack(anchor="w", padx=24)
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=24, pady=12)
        self.new = entry(row, placeholder_text="New learning task...")
        self.new.pack(side="left", fill="x", expand=True)
        self.new.bind("<Return>", lambda e: self.add())
        primary_btn(row, "Add", self.add, width=80, height=38).pack(side="left", padx=(8, 0))
        self.box = ctk.CTkScrollableFrame(self, fg_color=C["input"], corner_radius=10)
        self.box.pack(fill="both", expand=True, padx=24, pady=(0, 8))
        ghost_btn(self, "Close", self.destroy, width=110).pack(pady=12)
        self.render()
        self.after(150, lambda: (self.lift(), self.grab_set(), self.new.focus_set()))

    def render(self):
        for w in self.box.winfo_children():
            w.destroy()
        tasks = self.app.db.list_tasks(self.app.user["id"], self.rid)
        if not tasks:
            ctk.CTkLabel(self.box, text="No tasks yet.", text_color=C["muted"]).pack(pady=20)
        for task in tasks:
            r = ctk.CTkFrame(self.box, fg_color="transparent")
            r.pack(fill="x", pady=2)
            cb = ctk.CTkCheckBox(r, text=task["title"], fg_color=PURPLE, hover_color=PURPLE_H, text_color=C["text"],
                                 command=lambda i=task["id"]: self.toggle(i))
            if task["done"]:
                cb.select()
            cb.pack(side="left", padx=6, pady=4)
            ctk.CTkButton(r, text="🗑", width=30, height=28, fg_color="transparent", hover_color=C["hover"],
                          text_color=RED, command=lambda i=task["id"]: self.remove(i)).pack(side="right", padx=4)

    def add(self):
        title = self.new.get().strip()
        if not title:
            return
        self.app.db.add_task(self.app.user["id"], self.rid, title)
        self.new.delete(0, "end")
        self.changed()

    def toggle(self, tid):
        self.app.db.toggle_task(self.app.user["id"], tid)
        self.changed()

    def remove(self, tid):
        self.app.db.delete_task(self.app.user["id"], tid)
        self.changed()

    def changed(self):
        self.render()
        self.on_change()


# ------------------------------------------------------------ charts (canvas)
def new_canvas(parent, height):
    cv = tk.Canvas(parent, height=height, bg=col("card"), highlightthickness=0)
    return cv


def draw_line(cv, points, k=1.0):
    cv.delete("all")
    w, h = cv.winfo_width(), cv.winfo_height()
    if w < 60:
        return
    if not points:
        cv.create_text(w / 2, h / 2, text=t("No assessment scores yet"), fill=col("muted"), font=font(12))
        return
    l, r, tp, b = 40, 24, 26, 30
    for val in (0, 50, 100):
        y = h - b - (h - tp - b) * val / 100
        cv.create_line(l, y, w - r, y, fill=col("border"))
        cv.create_text(l - 8, y, text=str(val), fill=col("muted"), anchor="e", font=font(9))
    n = len(points)
    xs = [(l + w - r) / 2] if n == 1 else [l + 20 + (w - l - r - 40) * i / (n - 1) for i in range(n)]
    ys = [h - b - (h - tp - b) * min(max(v * k, 0), 100) / 100 for _, v in points]
    if n > 1:
        cv.create_line(*[c for p in zip(xs, ys) for c in p], fill=PURPLE, width=3, smooth=True)
    for x, y, (m, v) in zip(xs, ys, points):
        cv.create_oval(x - 5, y - 5, x + 5, y + 5, fill=PURPLE, outline=col("card"), width=2)
        if k >= 1:
            cv.create_text(x, y - 15, text=f"{v:g}", fill=col("text"), font=font(10, True))
        cv.create_text(x, h - 12, text=m, fill=col("muted"), font=font(10))


def draw_salary_bars(cv, rows):
    cv.delete("all")
    w, h = cv.winfo_width(), cv.winfo_height()
    if w < 60:
        return
    if not rows:
        cv.create_text(w / 2, h / 2, text=t("Add salary records to see the chart"), fill=col("muted"), font=font(12))
        return
    rows = rows[:8]
    mx = max(max(r["max_salary"], r["avg_salary"], r["min_salary"]) for r in rows) or 1
    colors = ("#7fa4a6", PURPLE, GREEN)
    gw = (w - 60) / len(rows)
    base = h - 34
    for i, r in enumerate(rows):
        x0 = 40 + gw * i + gw * 0.12
        bw = gw * 0.76 / 3
        for j, k in enumerate(("min_salary", "avg_salary", "max_salary")):
            bh = (base - 28) * r[k] / mx
            cv.create_rectangle(x0 + bw * j, base - bh, x0 + bw * (j + 1) - 3, base, fill=colors[j], outline="")
        label = r["job_title"][:14] + (f" ({r['experience'][:3]})" if r["experience"] else "")
        cv.create_text(x0 + bw * 1.5, h - 16, text=label, fill=col("muted"), font=font(9))
    cv.create_line(36, base, w - 10, base, fill=col("border"))
    for j, (name, c) in enumerate(zip((t("Min"), t("Avg"), t("Max")), colors)):
        cv.create_rectangle(w - 190 + j * 60, 8, w - 178 + j * 60, 20, fill=c, outline="")
        cv.create_text(w - 174 + j * 60, 14, text=name, anchor="w", fill=col("muted"), font=font(10))


# ------------------------------------------------------------ manage pages
class ManagePage(ctk.CTkFrame):
    """Generic table page: search, add, edit, delete, details."""

    def __init__(self, app, parent, key, add=False, embedded=False):
        super().__init__(parent, fg_color="transparent")
        self.app, self.key, self.cfg = app, key, PAGES[key]
        cfg = self.cfg
        if not embedded:
            hdr = page_header(self, cfg["title"], cfg["desc"])
            cap_btn(hdr, "＋  " + t(cfg["add"]), self.add_new, bg="bg").pack(side="right")
            if cfg.get("quiz"):
                cap_btn(hdr, "Take Quiz", lambda: QuizDialog(self.app, self.refresh), bg="bg", width=208, height=84, pill=(150, 42)).pack(side="right", padx=(0, 10))
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=32, pady=(0, 12))
        self.search = tk.StringVar()
        entry(bar, textvariable=self.search, placeholder_text="🔍  Search...").pack(side="left", fill="x", expand=True)
        self.search.trace_add("write", lambda *a: self.refresh())
        if embedded:
            cap_btn(bar, "＋  " + t(cfg["add"]), self.add_new, bg="bg", margin=16).pack(side="left", padx=(8, 0))
        if cfg.get("ideas"):
            ghost_btn(bar, "💡 Project Ideas", lambda: IdeasDialog(self.app, self.refresh), 150).pack(side="left", padx=(8, 0))
        if cfg.get("tasks"):
            ghost_btn(bar, "✔ Tasks", self.tasks, 90).pack(side="left", padx=(8, 0))
        if any(f.key == "link" for f in cfg["fields"]):
            ghost_btn(bar, "🔗 Open", self.open_link, 90).pack(side="left", padx=(8, 0))
        ghost_btn(bar, "Details", self.details, 90).pack(side="left", padx=(8, 0))
        ghost_btn(bar, "Edit", self.edit, 80).pack(side="left", padx=(8, 0))
        ghost_btn(bar, "Delete", self.delete, 80, RED).pack(side="left", padx=(8, 0))
        ghost_btn(bar, "Export", self.export, 90).pack(side="left", padx=(8, 0))

        if cfg.get("jobsearch"):
            self.build_jobsearch()
        card = card_frame(self)
        card.pack(fill="both", expand=True, padx=32, pady=(0, 12 if cfg.get("chart") else 28))
        card.grid_rowconfigure(0, weight=1)
        card.grid_columnconfigure(0, weight=1)
        ids = [k for _, k, _ in cfg["cols"]]
        self.tree = ttk.Treeview(card, columns=ids, show="headings", style="CB.Treeview", selectmode="browse")
        for label, k, w in cfg["cols"]:
            self.tree.heading(k, text=t(label), anchor="w")
            self.tree.column(k, width=w, minwidth=60, anchor="w", stretch=True)
        dark = ctk.get_appearance_mode() == "Dark"  # soft tones: status color blended into the normal text color
        for tag in TAGS:
            self.tree.tag_configure(tag, foreground=mix("#e6eeed", TAGS[tag], .55) if dark else mix("#14262b", TAGS_LIGHT[tag], .8))
        self.tree.tag_configure("odd", background=col("table"))
        self.tree.tag_configure("even", background=col("stripe"))
        sb = ctk.CTkScrollbar(card, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(10, 0), pady=10)
        sb.grid(row=0, column=1, sticky="ns", pady=10, padx=(0, 6))
        self.tree.bind("<Double-1>", lambda e: self.edit())
        self.empty = ctk.CTkFrame(card, fg_color=C["table"], corner_radius=0)
        self.empty_lbl = ctk.CTkLabel(self.empty, text="", font=font(14), text_color=C["muted"])
        self.empty_lbl.pack(pady=(8, 0))
        self.empty_btn = cap_btn(self.empty, cfg["add"], self.add_new, bg="table", art=True, width=330, height=196,
                                 pill=(210, 50), line=40, hand=.7, font_size=14)
        self.empty_shown = False
        self.canvas = None
        if cfg.get("chart"):
            box = card_frame(self)
            box.pack(fill="x", padx=32, pady=(0, 24))
            ctk.CTkLabel(box, text="Salary Comparison (Min / Avg / Max)", font=font(14, True),
                         text_color=C["text"]).pack(anchor="w", padx=18, pady=(12, 0))
            self.canvas = new_canvas(box, 210)
            self.canvas.pack(fill="x", padx=12, pady=(0, 10))
            self.canvas.bind("<Configure>", lambda e: self.draw_chart())
        self.refresh()
        if add:
            self.after(200, self.add_new)

    def build_jobsearch(self):
        box = card_frame(self)
        box.pack(fill="x", padx=32, pady=(0, 12))
        ctk.CTkLabel(box, text="Find jobs online", font=font(14, True), text_color=C["text"]).pack(side="left", padx=(18, 10), pady=12)
        self.jq = ctk.CTkComboBox(box, values=[r["title"] for r in catalog.ALL_PATHS], width=210, height=36,
                                  fg_color=C["input"], border_color=C["border"], button_color=PURPLE,
                                  button_hover_color=PURPLE_H, text_color=C["text"])
        self.jq.set("")
        self.jq.pack(side="left")
        cap_btn(box, "⬇ Fetch Jobs", self.fetch_ui, bg="card", margin=14, font_size=13).pack(side="left", padx=(8, 0))
        for name, _ in catalog.job_links("x"):
            gb = ghost_btn(box, name, lambda n=name: self.open_jobs(n), width=84)
            gb.configure(height=34)
            gb.pack(side="left", padx=(8, 0))
        ctk.CTkLabel(box, text="Online  •  via Remotive", font=font(11),
                     text_color=C["muted"]).pack(side="left", padx=14)

    def fetch_ui(self):
        q = self.jq.get().strip()
        self.app.fetch_jobs([q] if q else self.app.job_queries(), manual=True)

    def open_link(self):
        rid = self.selected()
        if rid is None:
            return
        link = (self.app.db.get(self.cfg["table"], self.app.user["id"], rid)["link"] or "").strip()
        if link:
            webbrowser.open(link)
        else:
            messagebox.showinfo("Link", "No link saved for this record.", parent=self.app)

    def open_jobs(self, site):
        q = self.jq.get().strip() or "developer"
        webbrowser.open(dict(catalog.job_links(q))[site])

    # data
    def rows(self):
        return self.app.db.list(self.cfg["table"], self.app.user["id"], self.search.get().strip())

    def refresh(self):
        rows = self.rows()
        self.tree.delete(*self.tree.get_children())
        sc = self.cfg["status"]
        for n, r in enumerate(rows):
            self.tree.insert("", "end", iid=str(r["id"]), tags=((status_tag(r[sc]),) if sc else ()) + (("odd", "even")[n % 2],),
                             values=[disp(k, r[k]) for _, k, _ in self.cfg["cols"]])
        if rows:
            self.empty.place_forget()
            self.empty_shown = False
        else:
            searching = bool(self.search.get().strip())
            self.empty_lbl.configure(text=t("No results found.") if searching
                                     else t("No records yet. Click “{}” to create one.").format(t(self.cfg["add"])))
            if searching:
                self.empty_btn.pack_forget()
            else:
                self.empty_btn.pack(pady=(0, 6))
                if not self.empty_shown:
                    self.empty_btn.restart()  # replay the pen-and-hand animation every time the empty state appears
            self.empty.place(relx=0.5, rely=0.5, anchor="center")
            self.empty_shown = True
        self.draw_chart()

    def draw_chart(self):
        if self.canvas is not None:
            draw_salary_bars(self.canvas, self.app.db.list("salaries", self.app.user["id"]))

    def selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select a record", "Please select a row from the table first.", parent=self.app)
            return None
        return int(sel[0])

    # actions
    def add_new(self):
        def save(data):
            self.validate(data)
            rid = self.app.db.add(self.cfg["table"], self.app.user["id"], data)
            if self.key == "roadmaps":  # a roadmap named like a catalog path gets its stages as tasks
                rm = catalog.BY_TITLE.get(data["name"].strip().lower())
                for stage, _ in (rm["stages"] if rm else []):
                    self.app.db.add_task(self.app.user["id"], rid, stage)
            self.refresh()
        FormDialog(self.app, t(self.cfg["add"]), self.cfg["fields"], None, save, autofill=self.cfg.get("autofill"))

    def edit(self):
        rid = self.selected()
        if rid is None:
            return
        row = dict(self.app.db.get(self.cfg["table"], self.app.user["id"], rid))

        def save(data):
            self.validate(data)
            self.app.db.update(self.cfg["table"], self.app.user["id"], rid, data)
            self.refresh()
        FormDialog(self.app, t("Edit") + ": " + t(self.cfg["title"]), self.cfg["fields"], row, save)

    def validate(self, data):
        if self.key == "salary" and not data["min_salary"] <= data["avg_salary"] <= data["max_salary"]:
            raise ValueError("Salaries must satisfy: minimum ≤ average ≤ maximum.")
        if self.key == "roadmaps" and data["start_date"] and data["due_date"] and data["due_date"] < data["start_date"]:
            raise ValueError("Due date cannot be before the start date.")

    def delete(self):
        rid = self.selected()
        if rid is not None and messagebox.askyesno("Delete", "Delete the selected record?", parent=self.app):
            self.app.db.delete(self.cfg["table"], self.app.user["id"], rid)
            self.refresh()

    def export(self):
        rows = self.rows()
        if not rows:
            return messagebox.showinfo("Export", "Nothing to export.", parent=self.app)
        cols = self.cfg["cols"]
        data = [[fmt(k, r[k]) for _, k, _ in cols] for r in rows]  # stored (English) values
        run_export(self.app, self.cfg["title"], [t(l) for l, _, _ in cols], [l for l, _, _ in cols], data)

    def details(self):
        rid = self.selected()
        if rid is not None:
            DetailsDialog(self.app, self.cfg["title"] + " - Details", self.cfg["fields"],
                          self.app.db.get(self.cfg["table"], self.app.user["id"], rid))

    def tasks(self):
        rid = self.selected()
        if rid is not None:
            name = self.tree.set(str(rid), "name")
            TasksDialog(self.app, rid, name, self.refresh)


# --------------------------------------------------------------- dashboard
class DashboardPage(ctk.CTkScrollableFrame):
    def __init__(self, app, parent):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        uid = app.user["id"]
        self.months = 6
        d = app.db.dashboard(uid, self.months)
        hdr = page_header(self, "Dashboard", t("Welcome back,") + f" {app.user['name']}. " + t("Here is your career overview."))
        qa = cap_btn(hdr, t("Quick Actions") + "  ▾", lambda: self.quick_menu(qa), bg="bg", width=232, height=84, pill=(172, 42))
        qa.pack(side="right")
        self.banner(app)

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=24)
        stats = [("🧭", "Total Career Paths", d["paths"], acc_text()), ("🛠", "Acquired Skills", d["skills"], GREEN),
                 ("📝", "Completed Assessments", d["assessments"], YELLOW), ("🗺", "Active Learning Plans", d["roadmaps"], ORANGE)]
        for i, (icon, name, val, color) in enumerate(stats):
            row.grid_columnconfigure(i, weight=1, uniform="s")
            c = card_frame(row)
            c.grid(row=0, column=i, sticky="nsew", padx=8, pady=6)
            ctk.CTkLabel(c, text=icon, width=46, height=46, corner_radius=14, fg_color=tint(color), font=("Segoe UI Emoji", 22)).pack(anchor="w", padx=20, pady=(16, 6))
            ctk.CTkLabel(c, text=name, font=font(12), text_color=C["muted"]).pack(anchor="w", padx=20)
            lbl = ctk.CTkLabel(c, text=str(val), font=font(32, True), text_color=color)
            lbl.pack(anchor="w", padx=20, pady=(0, 14))
            count_up(lbl, val)
            hover_card(c)

        if app.db.get_setting("daily_plan", "1") == "1":
            self.plan_card(app, uid)
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=24, pady=(6, 24))
        grid.grid_columnconfigure((0, 1), weight=1, uniform="g")

        # Career Progress Overview (line chart)
        box, head = self.section(grid, 0, 0, "Career Progress Overview")
        self.period = ctk.CTkComboBox(head, values=[t("Last 6 months"), t("Last 12 months")], width=150, height=30,
                                      state="readonly", fg_color=C["input"], border_color=C["border"],
                                      button_color=PURPLE, button_hover_color=PURPLE_H, text_color=C["text"],
                                      command=self.change_period)
        self.period.set(t("Last 6 months"))
        self.period.pack(side="right")
        ctk.CTkLabel(box, text="Average assessment score per month", font=font(11),
                     text_color=C["muted"]).pack(anchor="w", padx=18)
        self.trend = d["trend"]
        self.cv = new_canvas(box, 210)
        self.cv.pack(fill="both", expand=True, padx=12, pady=(4, 12))
        self.cv.bind("<Configure>", lambda e: draw_line(self.cv, self.trend))
        self.after(350, lambda: tween(self.cv, lambda f: draw_line(self.cv, self.trend, f), 800))

        # Learning Roadmaps Overview
        box, _ = self.section(grid, 0, 1, "Learning Roadmaps Overview")
        total = sum(d["roadmap_counts"].values())
        for name, color in (("Pending", YELLOW), ("In Progress", acc_text()), ("Completed", GREEN)):
            n = d["roadmap_counts"][name]
            r = ctk.CTkFrame(box, fg_color="transparent")
            r.pack(fill="x", padx=18, pady=8)
            ctk.CTkLabel(r, text=name, font=font(13), text_color=C["text"]).pack(side="left")
            ctk.CTkLabel(r, text=str(n), font=font(15, True), text_color=color).pack(side="right")
            bar = ctk.CTkProgressBar(box, height=8, progress_color=color, fg_color=C["input"])
            fresh_bar(bar, n / total if total else 0)
            bar.pack(fill="x", padx=18)
        ctk.CTkLabel(box, text="", height=10).pack()

        # Recent Assessments
        box, _ = self.section(grid, 1, 0, "Recent Assessments")
        self.items(box, [(a["name"], a["date"], ("-" if a["score"] is None else f"{a['score']:g}"),
                          GREEN if a["result"] == "Passed" else RED if a["result"] == "Failed" else YELLOW)
                         for a in d["recent_assessments"]], "No assessments yet.")
        # Recommended Jobs
        box, _ = self.section(grid, 1, 1, "Recommended Jobs")
        self.items(box, [(j["title"], j["company"], j["status"], TAGS.get(status_tag(j["status"]), col("muted")))
                         for j in d["jobs"]], "Save jobs to see them here.")
        # Recent Activities
        box, head_ = self.section(grid, 2, 0, "Recent Activities")
        ctk.CTkButton(head_, text="Clear", width=64, height=26, corner_radius=8, fg_color=C["input"], hover_color=C["hover"],
                      text_color=C["muted"], font=font(11), command=self.clear_activities).pack(side="right")
        self.items(box, [(tr_activity(a["text"]), a["created_at"][:16], "", col("muted")) for a in d["activities"]], "No activity yet.")
        # Upcoming Learning Deadlines
        box, _ = self.section(grid, 2, 1, "Upcoming Learning Deadlines")
        items = []
        for r in d["deadlines"]:
            try:
                days = (datetime.strptime(r["due_date"], "%Y-%m-%d").date() - date.today()).days
            except ValueError:
                continue
            txt = t("Due today") if days == 0 else (t("In {} days").format(days) if days > 0 else t("Overdue {}d").format(-days))
            items.append((r["name"], r["due_date"], txt, RED if days < 0 else ORANGE if days <= 7 else GREEN))
        self.items(box, items, "No upcoming deadlines.")

    def banner(self, app):
        """Welcome banner: greeting on the left, the capsule with its pen lines and hand on the right."""
        box = card_frame(self)
        box.pack(fill="x", padx=32, pady=(0, 12))
        left = ctk.CTkFrame(box, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=28, pady=24)
        ctk.CTkLabel(left, text=t("Ready for the next step,") + f" {app.user['name']}?", font=font(24, True),
                     text_color=C["text"], anchor="w", justify="left", wraplength=520).pack(anchor="w", pady=(18, 0))
        ctk.CTkLabel(left, text="Pick a path, tick a step, and watch your progress grow.", font=font(13), text_color=C["muted"],
                     anchor="w", justify="left", wraplength=480).pack(anchor="w", pady=(8, 0))
        cap_btn(box, "Explore Your Career", lambda: app.navigate("paths"), bg="card", art=True, width=350, height=204,
                pill=(236, 52), line=44, hand=.7, font_size=14).pack(side="right", padx=22, pady=6)

    def plan_card(self, app, uid):
        card = card_frame(self)
        card.pack(fill="x", padx=32, pady=(6, 2))
        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(14, 2))
        ctk.CTkLabel(head, text="🎯  Today's Plan", font=font(15, True), text_color=C["text"]).pack(side="left")
        ctk.CTkLabel(head, text="Suggested automatically from your learning progress", font=font(11),
                     text_color=C["muted"]).pack(side="left", padx=12)
        for rm, step in automation.daily_plan(app.db, uid):
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=18, pady=2)
            var = tk.BooleanVar(value=False)
            cb = ctk.CTkCheckBox(row, text=step, variable=var, fg_color=PURPLE, hover_color=PURPLE_H,
                                 text_color=C["text"], font=font(13))
            cb.configure(command=lambda r=rm, s=step, v=var, c=cb: self.tick_plan(r, s, v, c))
            cb.pack(side="left", pady=3)
            ctk.CTkButton(row, text=f"{rm['icon']} {rm['title']}", height=26, corner_radius=13, fg_color=C["input"],
                          hover_color=C["hover"], text_color=C["muted"], font=font(11),
                          command=lambda k=rm["key"]: app.navigate("learn", open_key=k)).pack(side="left", padx=10)
        ctk.CTkLabel(card, text="", height=8).pack()

    def clear_activities(self):
        self.app.db.clear_activities(self.app.user["id"])
        self.app.toast(t("Activity history cleared."), YELLOW)
        self.app.navigate("dashboard")

    def tick_plan(self, rm, step, var, cb):
        on = bool(var.get())
        self.app.db.toggle_step(self.app.user["id"], rm["key"], step, on, rm["category"], rm["title"])
        cb.configure(text_color=C["muted"] if on else C["text"])
        if on:
            self.app.toast(t("Saved") + ": " + step, GREEN)

    def section(self, grid, r, c, title):
        f = card_frame(grid)
        f.grid(row=r, column=c, sticky="nsew", padx=8, pady=8)
        head = ctk.CTkFrame(f, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(14, 6))
        ctk.CTkLabel(head, text=title, font=font(15, True), text_color=C["text"]).pack(side="left")
        return f, head

    def items(self, box, items, empty):
        if not items:
            ctk.CTkLabel(box, text=empty, font=font(13), text_color=C["muted"]).pack(pady=36)
            return
        for left, sub, right, color in items:
            r = ctk.CTkFrame(box, fg_color=C["input"], corner_radius=8)
            r.pack(fill="x", padx=18, pady=3)
            tf = ctk.CTkFrame(r, fg_color="transparent")
            tf.pack(side="left", padx=12, pady=6)
            ctk.CTkLabel(tf, text=left[:42], font=font(13, True), text_color=C["text"]).pack(anchor="w")
            if sub:
                ctk.CTkLabel(tf, text=sub, font=font(11), text_color=C["muted"]).pack(anchor="w")
            if right:
                ctk.CTkLabel(r, text=right, font=font(12, True), text_color=color).pack(side="right", padx=12)
        ctk.CTkLabel(box, text="", height=8).pack()

    def change_period(self, value):
        months = 12 if "12" in value else 6
        self.trend = self.app.db.score_trend(self.app.user["id"], months)
        tween(self.cv, lambda f: draw_line(self.cv, self.trend, f), 700)

    def quick_menu(self, btn):
        m = tk.Menu(self, tearoff=0, font=font(11), bg=col("card"), fg=col("text"), activebackground=PURPLE,
                    activeforeground="#ffffff", bd=0)
        for key, label in (("paths", "Add Career Path"), ("skills", "Add Skill"), ("roadmaps", "Add Learning Roadmap"),
                           ("assessments", "Add Assessment"), ("jobs", "Add Job"), ("portfolio", "Add Portfolio Project")):
            m.add_command(label="  " + t(label) + "  ", command=lambda k=key: self.app.navigate(k, add=True))
        m.tk_popup(btn.winfo_rootx(), btn.winfo_rooty() + btn.winfo_height() + 4)


# ------------------------------------------------------------------- learn
class RoadmapDiagram(ctk.CTkFrame):
    """roadmap.sh-style diagram drawn on a canvas: stages on a spine, topics on both sides. Click a topic to tick it."""

    def __init__(self, parent, rm, done, on_click):
        super().__init__(parent, fg_color=C["card"], corner_radius=14, border_width=1, border_color=C["border"])
        self.rm, self.done, self.on_click, self._cw, self.count = rm, done, on_click, 0, 0
        self.cv = tk.Canvas(self, bg=col("card"), highlightthickness=0)
        sb = ctk.CTkScrollbar(self, command=self.cv.yview)
        self.cv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y", padx=(0, 4), pady=6)
        self.cv.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        self.cv.bind("<Configure>", self._cfg)
        self.cv.bind("<Enter>", self._enter)
        self.cv.bind("<Leave>", self._leave)

    def _cfg(self, e):
        if abs(e.width - self._cw) > 30:
            self._cw = e.width
            self.draw()

    def _enter(self, e):
        self.cv.bind_all("<MouseWheel>", lambda ev: self.cv.yview_scroll(int(-ev.delta / 120) * 3, "units"))
        self.cv.bind_all("<Button-4>", lambda ev: self.cv.yview_scroll(-3, "units"))
        self.cv.bind_all("<Button-5>", lambda ev: self.cv.yview_scroll(3, "units"))

    def _leave(self, e):
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.cv.unbind_all(ev)

    def rrect(self, x0, y0, x1, y1, r=10, **kw):
        pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1, x0, y1,
               x0, y1 - r, x0, y0 + r, x0, y0]
        return self.cv.create_polygon(pts, smooth=True, **kw)

    def draw(self):
        cv = self.cv
        cv.delete("all")
        cv.configure(bg=col("card"))
        W = max(self._cw, 720)
        cx, stage_w, gap, row_h, node_h = W / 2, 190, 46, 48, 38
        node_w = min(250, (W - stage_w) / 2 - gap - 24)
        y, prev, i = 28, None, 0
        self.index = {}
        for si, (stage, steps) in enumerate(self.rm["stages"]):
            left, right = steps[0::2], steps[1::2]
            h = max(len(left), len(right), 1) * row_h
            mid = y + h / 2
            if prev is not None:
                cv.create_line(cx, prev, cx, mid - 24, fill=PURPLE, width=3)
            self.rrect(cx - stage_w / 2, mid - 24, cx + stage_w / 2, mid + 24, r=12, fill=PURPLE, outline="")
            cv.create_text(cx, mid, text="", fill="#ffffff", font=font(11, True), width=stage_w - 16, tags=(f"stt{si}",))
            for side, lst in ((-1, left), (1, right)):
                off = (h - len(lst) * row_h) / 2
                for j, step in enumerate(lst):
                    ny = y + off + j * row_h + row_h / 2
                    if side < 0:
                        x1 = cx - stage_w / 2 - gap
                        x0 = x1 - node_w
                        tx = x1
                    else:
                        x0 = cx + stage_w / 2 + gap
                        x1 = x0 + node_w
                        tx = x0
                    bx = cx + side * (stage_w / 2 + gap / 2)
                    cv.create_line(cx + side * stage_w / 2, mid, bx, mid, bx, ny, tx, ny, fill=col("border"), width=2, dash=(4, 3))
                    self.index[step] = i
                    self.rrect(x0, ny - node_h / 2, x1, ny + node_h / 2, fill="", outline="", width=2,
                               tags=("node", f"s{i}", f"r{i}"))
                    cv.create_text((x0 + x1) / 2, ny, text=step, width=node_w - 14, font=font(10),
                                   tags=("node", f"s{i}", f"t{i}"))
                    cv.tag_bind(f"s{i}", "<Button-1>", lambda e, s=step: self.on_click(s))
                    i += 1
            prev, y = mid + 24, y + h + 26
        cv.tag_bind("node", "<Enter>", lambda e: cv.configure(cursor="hand2"))
        cv.tag_bind("node", "<Leave>", lambda e: cv.configure(cursor=""))
        cv.configure(scrollregion=(0, 0, W, y + 10))
        self.count = i
        self.paint()

    def paint(self):
        if not getattr(self, "index", None):
            return
        dark = ctk.get_appearance_mode() == "Dark"
        for step, i in self.index.items():
            if step in self.done:
                self.cv.itemconfigure(f"r{i}", fill="#14532d" if dark else "#bbf7d0", outline=GREEN)
                self.cv.itemconfigure(f"t{i}", fill="#ffffff" if dark else "#14532d")
            else:
                self.cv.itemconfigure(f"r{i}", fill=col("input"), outline=col("border"))
                self.cv.itemconfigure(f"t{i}", fill=col("text"))
        for si, (stage, steps) in enumerate(self.rm["stages"]):
            got = sum(1 for s in steps if s in self.done)
            self.cv.itemconfigure(f"stt{si}", text=f"{si + 1}. {t(stage)}  ({got}/{len(steps)})")


class LearnPage(ctk.CTkFrame):
    """Pick a roadmap, then tick steps as you learn them."""

    def __init__(self, app, parent, open_key=None):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.uid = app.user["id"]
        self.show_detail(open_key) if open_key in catalog.BY_KEY else self.show_grid()

    def reset(self):
        for w in self.winfo_children():
            w.destroy()

    # ---- all roadmaps
    def show_grid(self):
        self.reset()
        self.mode = "grid"
        hdr = page_header(self, "Learn a Skill", "Pick a roadmap and follow it step by step")
        cap_btn(hdr, "Take Quiz", lambda: QuizDialog(self.app, None), bg="bg", width=208, height=84, pill=(150, 42)).pack(side="right")
        self.q = tk.StringVar()
        entry(self, textvariable=self.q, placeholder_text="🔍  Search roadmaps...").pack(fill="x", padx=32, pady=(0, 12))
        self.q.trace_add("write", lambda *a: self.fill_cards())
        self.body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        self.cards = None
        self.fill_cards()

    def fill_cards(self):
        if self.cards is not None:
            self.cards.destroy()
        self.cards = ctk.CTkFrame(self.body, fg_color="transparent")
        self.cards.pack(fill="both", expand=True)
        counts = self.app.db.learn_counts(self.uid)
        text = self.q.get().strip().lower()
        shown = [r for r in catalog.ROADMAPS if text in r["title"].lower() or text in r["desc"].lower()
                 or text in r["category"].lower()]
        for i, r in enumerate(shown):
            self.cards.grid_columnconfigure(i % 3, weight=1, uniform="lc")
            c = card_frame(self.cards)
            c.grid(row=i // 3, column=i % 3, sticky="nsew", padx=8, pady=8)
            ctk.CTkLabel(c, text=r["icon"], font=("Segoe UI Emoji", 28)).pack(anchor="w", padx=18, pady=(14, 0))
            ctk.CTkLabel(c, text=r["title"], font=font(16, True), text_color=C["text"]).pack(anchor="w", padx=18)
            ctk.CTkLabel(c, text=f"{t(r['difficulty'])}  •  {r['duration']}", font=font(11),
                         text_color=PURPLE).pack(anchor="w", padx=18)
            ctk.CTkLabel(c, text=r["desc"], font=font(12), text_color=C["muted"], wraplength=240,
                         justify="left").pack(anchor="w", padx=18, pady=(4, 8))
            n = counts.get(r["key"], 0)
            bar = ctk.CTkProgressBar(c, height=7, progress_color=PURPLE, fg_color=C["input"])
            fresh_bar(bar, n / r["total"])
            bar.pack(fill="x", padx=18)
            hover_card(c)
            ctk.CTkLabel(c, text=f"{n} / {r['total']} " + t("steps"), font=font(11),
                         text_color=C["muted"]).pack(anchor="w", padx=18, pady=(2, 6))
            actions = ctk.CTkFrame(c, fg_color="transparent")
            actions.pack(fill="x", padx=18, pady=(0, 16))
            if n:
                ctk.CTkButton(actions, text="🗑", width=40, height=34, corner_radius=10, fg_color=C["input"], hover_color=RED,
                              text_color=RED, command=lambda k=r["key"]: self.delete_progress(k)).pack(side="right", padx=(8, 0))
            primary_btn(actions, "Continue" if n else "Start", lambda k=r["key"]: self.show_detail(k), height=34).pack(
                side="left", fill="x", expand=True)
        if not shown:
            ctk.CTkLabel(self.cards, text="No results found.", text_color=C["muted"]).pack(pady=40)

    # ---- one roadmap
    def show_detail(self, key):
        self.reset()
        self.mode = "detail"
        self.rm = rm = catalog.BY_KEY[key]
        self.done = self.app.db.learn_done(self.uid, key)
        self.diagram, self.stage_labels = None, {}
        hdr = page_header(self, rm["icon"] + "  " + rm["title"], rm["desc"])
        ghost_btn(hdr, "Open on roadmap.sh", lambda: webbrowser.open(rm["url"]), 190).pack(side="right")
        ghost_btn(hdr, "← All Roadmaps", self.show_grid, 150).pack(side="right", padx=8)
        ghost_btn(hdr, "🗑 Delete progress", lambda: self.delete_progress(key), 170, RED).pack(side="right")
        top = card_frame(self)
        top.pack(fill="x", padx=32, pady=(0, 10))
        row = ctk.CTkFrame(top, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=(12, 4))
        self.plabel = ctk.CTkLabel(row, text="", font=font(14, True), text_color=C["text"])
        self.plabel.pack(side="left")
        seg = ctk.CTkSegmentedButton(row, values=[t("Diagram"), t("Checklist")], selected_color=PURPLE,
                                     selected_hover_color=PURPLE_H, unselected_hover_color=C["hover"],
                                     command=lambda v: self.build_view("diagram" if v == t("Diagram") else "list"))
        seg.set(t("Diagram"))
        seg.pack(side="right")
        self.pbar = ctk.CTkProgressBar(top, height=10, progress_color=PURPLE, fg_color=C["input"])
        self.pbar.set(0)
        self.pbar.pack(fill="x", padx=18)
        ctk.CTkLabel(top, text="Tick a step when you finish it. Ticked steps are added to your Skills automatically.",
                     font=font(11), text_color=C["muted"]).pack(anchor="w", padx=18, pady=(4, 12))
        self.viewbox = ctk.CTkFrame(self, fg_color="transparent")
        self.viewbox.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        self.build_view("diagram")

    def build_view(self, mode):
        for w in self.viewbox.winfo_children():
            w.destroy()
        self.diagram, self.stage_labels = None, {}
        if mode == "diagram":
            self.diagram = RoadmapDiagram(self.viewbox, self.rm, self.done, lambda s: self.set_step(s, s not in self.done))
            self.diagram.pack(fill="both", expand=True, padx=8)
        else:
            body = ctk.CTkScrollableFrame(self.viewbox, fg_color="transparent")
            body.pack(fill="both", expand=True)
            for si, (stage, steps) in enumerate(self.rm["stages"], 1):
                box = card_frame(body)
                box.pack(fill="x", padx=8, pady=6)
                lab = ctk.CTkLabel(box, text="", font=font(15, True), text_color=C["text"])
                lab.pack(anchor="w", padx=18, pady=(12, 4))
                self.stage_labels[stage] = (lab, si, steps)
                for step in steps:
                    var = tk.BooleanVar(value=step in self.done)
                    ctk.CTkCheckBox(box, text=step, variable=var, fg_color=PURPLE, hover_color=PURPLE_H,
                                    text_color=C["text"], font=font(13),
                                    command=lambda s=step, v=var: self.set_step(s, bool(v.get()))).pack(anchor="w", padx=22, pady=4)
                ctk.CTkLabel(box, text="", height=6).pack()
        self.refresh_progress()

    def delete_progress(self, key):
        rm = catalog.BY_KEY[key]
        if not messagebox.askyesno("Delete progress", "Delete your progress in this roadmap? The roadmap itself stays and you can start it again.", parent=self.app):
            return
        also = messagebox.askyesno("Delete progress", "Also remove the skills that were added from this roadmap?", parent=self.app)
        self.app.db.delete_learn(self.uid, key, rm["title"], [x for _, st in rm["stages"] for x in st], also)
        self.app.toast(t("Progress deleted. You can start again."), YELLOW)
        self.show_detail(key) if self.mode == "detail" else self.show_grid()

    def set_step(self, step, on):
        rm = self.rm
        self.app.db.toggle_step(self.uid, rm["key"], step, on, rm["category"], rm["title"])
        (self.done.add if on else self.done.discard)(step)
        self.refresh_progress()

    def refresh_progress(self):
        total, n = self.rm["total"], len(self.done)
        self.plabel.configure(text=f"{n} / {total} " + t("steps") + f"   ({round(100 * n / total)}%)")
        grow(self.pbar, n / total)
        if self.diagram is not None:
            self.diagram.paint()
        for stage, (lab, si, steps) in self.stage_labels.items():
            got = sum(1 for s in steps if s in self.done)
            lab.configure(text=f"{si}. {t(stage)}   ({got}/{len(steps)})")


class QuizDialog(ctk.CTkToplevel):
    """10-question level quiz. The result is saved to Assessments and Skills."""

    def __init__(self, app, on_done=None):
        super().__init__(app)
        self.app, self.on_done, self.body = app, on_done, None
        self.title(t("Level Quiz"))
        self.configure(fg_color=C["card"])
        center(app, 720, 640)
        self.transient(app)
        self.after(150, lambda: (self.lift(), self.grab_set(), self.focus_force()))
        self.pick()

    def clear(self):
        if self.body is not None:
            self.body.destroy()
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=28, pady=22)
        return self.body

    def pick(self):
        b = self.clear()
        ctk.CTkLabel(b, text="Level Quiz", font=font(22, True), text_color=C["text"]).pack(anchor="w")
        ctk.CTkLabel(b, text="Choose a topic to test your level", font=font(13), text_color=C["muted"]).pack(anchor="w", pady=(0, 14))
        for tr in catalog.TRACKS:
            row = ctk.CTkFrame(b, fg_color=C["input"], corner_radius=12)
            row.pack(fill="x", pady=5)
            ctk.CTkLabel(row, text=tr["icon"], font=("Segoe UI Emoji", 24)).pack(side="left", padx=16, pady=12)
            col_ = ctk.CTkFrame(row, fg_color="transparent")
            col_.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(col_, text=tr["title"], font=font(15, True), text_color=C["text"]).pack(anchor="w")
            ctk.CTkLabel(col_, text=tr["desc"] + "  •  " + t("10 questions"), font=font(11), text_color=C["muted"]).pack(anchor="w")
            primary_btn(row, "Start", lambda x=tr: self.start(x), width=90, height=34).pack(side="right", padx=14)
        ghost_btn(b, "Close", self.destroy, 100).pack(anchor="e", pady=(12, 0))

    def start(self, track):
        self.track, self.i, self.picked = track, 0, []
        self.qs = []
        for q, opts, ans, expl in random.sample(track["questions"], len(track["questions"])):
            order = random.sample(range(4), 4)
            self.qs.append((q, [opts[j] for j in order], order.index(ans), expl))
        self.ask()

    def ask(self):
        q, opts, _, _ = self.qs[self.i]
        b = self.clear()
        ctk.CTkLabel(b, text=t("Question") + f" {self.i + 1} / {len(self.qs)}", font=font(13, True), text_color=PURPLE).pack(anchor="w")
        bar = ctk.CTkProgressBar(b, height=8, progress_color=PURPLE, fg_color=C["input"])
        bar.set(max(self.i - 1, 0) / len(self.qs))
        grow(bar, self.i / len(self.qs))
        bar.pack(fill="x", pady=(6, 18))
        ctk.CTkLabel(b, text=q, font=font(18, True), text_color=C["text"], wraplength=620, justify="left").pack(anchor="w", pady=(0, 14))
        self.var = tk.IntVar(value=-1)
        for j, o in enumerate(opts):
            ctk.CTkRadioButton(b, text=o, variable=self.var, value=j, fg_color=PURPLE, hover_color=PURPLE_H,
                               text_color=C["text"], font=font(14)).pack(anchor="w", pady=7, padx=6)
        self.msg = ctk.CTkLabel(b, text="", text_color=RED, font=font(12))
        self.msg.pack(anchor="w", pady=(10, 0))
        foot = ctk.CTkFrame(b, fg_color="transparent")
        foot.pack(side="bottom", fill="x")
        primary_btn(foot, "Finish" if self.i == len(self.qs) - 1 else "Next", self.next, width=130).pack(side="right")
        ghost_btn(foot, "Cancel", self.destroy, 100).pack(side="right", padx=8)

    def next(self):
        if self.var.get() < 0:
            self.msg.configure(text="Choose an answer first.")
            return
        self.picked.append(self.var.get())
        self.i += 1
        self.ask() if self.i < len(self.qs) else self.finish()

    def finish(self):
        tr, db, uid = self.track, self.app.db, self.app.user["id"]
        score = sum(1 for (q, o, a, e), p in zip(self.qs, self.picked) if p == a)
        pct, level = score * 10, catalog.level_for(score)
        try:
            db.add("assessments", uid, dict(name=f"Level Quiz: {tr['title']}", category=tr["category"], questions=len(self.qs),
                                            score=pct, result="Passed" if pct >= 60 else "Failed", date=date.today().isoformat()))
            db.upsert_skill(uid, tr["title"], tr["category"], level, pct, catalog.BY_KEY[tr["roadmap"]]["title"],
                            "Acquired" if pct >= 80 else "Learning")
            saved = True
        except Exception:
            saved = False
        if self.on_done:
            self.on_done()
        b = self.clear()
        ctk.CTkLabel(b, text="Your result", font=font(14), text_color=C["muted"]).pack()
        big = ctk.CTkLabel(b, text="0 / 10", font=font(46, True), text_color=PURPLE)
        big.pack()
        tween(big, lambda f: big.configure(text=f"{round(score * f)} / {len(self.qs)}"), 900)
        color = GREEN if level == "Advanced" else YELLOW if level == "Intermediate" else ORANGE
        ctk.CTkLabel(b, text=t("Your level:") + " " + t(level), font=font(18, True), text_color=color).pack()
        advice = {"Beginner": "Start from the first stage of the roadmap.",
                  "Intermediate": "Good base. Continue from the middle stages of the roadmap.",
                  "Advanced": "Strong! Focus on the advanced stages and real projects."}[level]
        ctk.CTkLabel(b, text=advice, font=font(13), text_color=C["muted"], wraplength=600).pack(pady=(4, 0))
        if saved:
            ctk.CTkLabel(b, text="Result saved to Assessments and Skills.", font=font(11), text_color=GREEN).pack()
        ctk.CTkLabel(b, text="Review your mistakes", font=font(14, True), text_color=C["text"]).pack(anchor="w", pady=(12, 4))
        box = ctk.CTkScrollableFrame(b, fg_color=C["input"], corner_radius=10, height=190)
        box.pack(fill="both", expand=True)
        wrong = [(q, o, a, e, p) for (q, o, a, e), p in zip(self.qs, self.picked) if p != a]
        if not wrong:
            ctk.CTkLabel(box, text="Perfect! No mistakes.", text_color=GREEN, font=font(13)).pack(pady=24)
        for q, o, a, e, p in wrong:
            ctk.CTkLabel(box, text=q, font=font(12, True), text_color=C["text"], wraplength=500, justify="left").pack(anchor="w", padx=10, pady=(8, 0))
            ctk.CTkLabel(box, text=t("Your answer:") + " " + o[p], font=font(11), text_color=RED, wraplength=500, justify="left").pack(anchor="w", padx=10)
            ctk.CTkLabel(box, text=t("Correct answer:") + " " + o[a] + "  —  " + e, font=font(11), text_color=GREEN, wraplength=500, justify="left").pack(anchor="w", padx=10)
        foot = ctk.CTkFrame(b, fg_color="transparent")
        foot.pack(fill="x", pady=(12, 0))
        primary_btn(foot, "Open Roadmap", self.open_roadmap, width=150).pack(side="right")
        ghost_btn(foot, "Retake", self.pick, 100).pack(side="right", padx=8)
        ghost_btn(foot, "Close", self.destroy, 90).pack(side="right")

    def open_roadmap(self):
        key = self.track["roadmap"]
        self.destroy()
        self.app.navigate("learn", open_key=key)


# ------------------------------------------------- career paths + salary explorer
def choose_path(app, r):
    """Add a catalog path to My Paths. Returns False if it is already there."""
    uid = app.user["id"]
    if r["title"].lower() in {n.lower() for n in app.db.names("career_paths", uid)}:
        return False
    data = (catalog.path_autofill(r["title"]) if r["detailed"]
            else dict(category=r["category"], difficulty="", duration="", required_skills="", description=r["desc"]))
    data.update(name=r["title"], status="Planned")
    app.db.add("career_paths", uid, data)
    return True


def remove_path(app, r):
    """Delete a path from My Paths (asks first). Returns True if it was removed."""
    if not messagebox.askyesno("Remove from My Paths", "Remove this path from My Paths?", parent=app):
        return False
    return app.db.remove_path(app.user["id"], r["title"])


def danger_btn(parent, text, command, width=170):
    return ctk.CTkButton(parent, text=text, command=command, width=width, height=40, corner_radius=10, fg_color=RED,
                         hover_color="#d65454", text_color="#ffffff", font=font(13, True))


def seg_button(parent, values, command):
    return ctk.CTkSegmentedButton(parent, values=[t(v) for v in values], selected_color=PURPLE,
                                  selected_hover_color=PURPLE_H, unselected_hover_color=C["hover"], command=command)


class PathsPage(ctk.CTkFrame):
    """Explore every path (like roadmap.sh) and choose; or manage the paths you chose."""

    def __init__(self, app, parent, add=False):
        super().__init__(parent, fg_color="transparent")
        self.app, self.uid = app, app.user["id"]
        page_header(self, "Career Paths", "Explore every path and choose the one you want")
        self.tabs = seg_button(self, ["Explore Paths", "My Paths"], self.switch)
        self.tabs.pack(anchor="w", padx=32, pady=(0, 10))
        self.area = ctk.CTkFrame(self, fg_color="transparent")
        self.area.pack(fill="both", expand=True)
        if add:
            self.tabs.set(t("My Paths"))
            self.show_mine(add=True)
        else:
            self.tabs.set(t("Explore Paths"))
            self.show_explore()

    def clear(self):
        for w in self.area.winfo_children():
            w.destroy()

    def switch(self, value):
        self.show_mine() if value == t("My Paths") else self.show_explore()

    def show_mine(self, add=False):
        self.clear()
        ManagePage(self.app, self.area, "paths", add, embedded=True).pack(fill="both", expand=True)

    def show_explore(self):
        self.clear()
        bar = ctk.CTkFrame(self.area, fg_color="transparent")
        bar.pack(fill="x", padx=32, pady=(0, 10))
        self.group = seg_button(bar, ["Role-based", "Skill-based"], lambda v: self.fill_cards())
        self.group.set(t("Role-based"))
        self.group.pack(side="left")
        self.q = tk.StringVar()
        entry(bar, textvariable=self.q, placeholder_text="🔍  Search...").pack(side="left", fill="x", expand=True, padx=10)
        self.q.trace_add("write", lambda *a: self.fill_cards())
        self.cat = ctk.CTkComboBox(bar, values=[t("All")] + list(catalog.CAT_ICON), width=210, height=38, state="readonly",
                                   fg_color=C["input"], border_color=C["border"], button_color=PURPLE,
                                   button_hover_color=PURPLE_H, text_color=C["text"], command=lambda v: self.fill_cards())
        self.cat.set(t("All"))
        self.cat.pack(side="left")
        self.body = ctk.CTkScrollableFrame(self.area, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        self.cards = None
        self.fill_cards()

    def fill_cards(self):
        if self.cards is not None:
            self.cards.destroy()
        self.cards = ctk.CTkFrame(self.body, fg_color="transparent")
        self.cards.pack(fill="both", expand=True)
        grp = "role" if self.group.get() == t("Role-based") else "skill"
        text, cat = self.q.get().strip().lower(), untr(self.cat.get())
        mine = {n.lower() for n in self.app.db.names("career_paths", self.uid)}
        shown = [r for r in catalog.ALL_PATHS if (r["group"] == grp or text) and (text in r["title"].lower())
                 and (cat in ("All", "") or r["category"] == cat)]
        for i, r in enumerate(shown):
            self.cards.grid_columnconfigure(i % 3, weight=1, uniform="pc")
            c = card_frame(self.cards)
            c.grid(row=i // 3, column=i % 3, sticky="nsew", padx=6, pady=6)
            hover_card(c)
            ctk.CTkLabel(c, text=f"{r['icon']}  {r['title']}", font=font(14, True), text_color=C["text"]).pack(anchor="w", padx=14, pady=(12, 0))
            sub = t("Role-based" if r["group"] == "role" else "Skill-based") + "  •  " + t(r["category"])
            if r["detailed"]:
                sub = f"{t(r['difficulty'])}  •  {r['duration']}"
            ctk.CTkLabel(c, text=sub, font=font(11), text_color=PURPLE if r["detailed"] else C["muted"]).pack(anchor="w", padx=14)
            row = ctk.CTkFrame(c, fg_color="transparent")
            row.pack(fill="x", padx=14, pady=(8, 12))
            ctk.CTkButton(row, text="Details", width=70, height=30, corner_radius=8, fg_color=C["input"], hover_color=C["hover"],
                          text_color=C["text"], command=lambda k=r["key"]: self.app.navigate("salary", open_key=k)).pack(side="left")
            b = primary_btn(row, "Choose", None, width=80, height=30)
            b.configure(command=lambda r=r, b=b: self.pick(r, b))
            b.pack(side="right")
            if r["title"].lower() in mine:
                b.configure(text="✔ Added", fg_color=GREEN, hover_color=RED, command=lambda r=r: self.unpick(r))
        if not shown:
            ctk.CTkLabel(self.cards, text="No results found.", text_color=C["muted"]).pack(pady=40)

    def pick(self, r, btn):
        choose_path(self.app, r)
        btn.configure(text="✔ Added", fg_color=GREEN, hover_color=RED, command=lambda: self.unpick(r))

    def unpick(self, r):
        if remove_path(self.app, r):
            self.app.toast(t("Removed from My Paths."), YELLOW)
            self.fill_cards()


class SalaryPage(ctk.CTkFrame):
    """Pick a path and see roles, tools, rough salaries by region, and links to job sites."""

    def __init__(self, app, parent, open_key=None):
        super().__init__(parent, fg_color="transparent")
        self.app, self.uid = app, app.user["id"]
        page_header(self, "Salary Insights", "Pick a path to see roles, salaries and jobs")
        self.tabs = seg_button(self, ["Explore a Path", "My Salary Records"], self.switch)
        self.tabs.pack(anchor="w", padx=32, pady=(0, 10))
        self.area = ctk.CTkFrame(self, fg_color="transparent")
        self.area.pack(fill="both", expand=True)
        self.tabs.set(t("Explore a Path"))
        self.show_explore(open_key)

    def clear(self):
        for w in self.area.winfo_children():
            w.destroy()

    def switch(self, value):
        if value == t("My Salary Records"):
            self.clear()
            ManagePage(self.app, self.area, "salary", embedded=True).pack(fill="both", expand=True)
        else:
            self.show_explore(None)

    def show_explore(self, key):
        self.clear()
        bar = ctk.CTkFrame(self.area, fg_color="transparent")
        bar.pack(fill="x", padx=32, pady=(0, 10))
        self.pick = ctk.CTkComboBox(bar, values=[r["title"] for r in catalog.ALL_PATHS], width=380, height=40,
                                    fg_color=C["input"], border_color=C["border"], button_color=PURPLE,
                                    button_hover_color=PURPLE_H, text_color=C["text"], font=font(13),
                                    command=lambda v: self.lookup(v))
        self.pick.set("")
        self.pick.pack(side="left")
        self.pick.bind("<Return>", lambda e: self.lookup(self.pick.get()))
        primary_btn(bar, "Show", lambda: self.lookup(self.pick.get()), width=90, height=40).pack(side="left", padx=8)
        ctk.CTkLabel(bar, text="Search a path...", font=font(11), text_color=C["muted"]).pack(side="left", padx=6)
        self.body = ctk.CTkScrollableFrame(self.area, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        self.content = None
        if key in catalog.ALL_BY_KEY:
            self.pick.set(catalog.ALL_BY_KEY[key]["title"])
            self.show(key)
        else:
            self.hint()

    def new_content(self):
        if self.content is not None:
            self.content.destroy()
        self.content = ctk.CTkFrame(self.body, fg_color="transparent")
        self.content.pack(fill="both", expand=True)
        return self.content

    def hint(self):
        c = self.new_content()
        ctk.CTkLabel(c, text="Search a path...", font=font(16, True), text_color=C["text"]).pack(pady=(30, 10))
        row = ctk.CTkFrame(c, fg_color="transparent")
        row.pack()
        for k in ("frontend", "backend", "data-analyst", "devops", "cyber-security", "ai-engineer", "android", "python"):
            r = catalog.ALL_BY_KEY[k]
            ctk.CTkButton(row, text=f"{r['icon']} {r['title']}", height=36, corner_radius=18, fg_color=C["card"],
                          hover_color=C["hover"], border_width=1, border_color=C["border"], text_color=C["text"],
                          command=lambda k=k: self.show(k)).pack(side="left", padx=5, pady=4)

    def lookup(self, text):
        r = catalog.ALL_BY_TITLE.get(text.strip().lower())
        if not r:
            hits = catalog.search_paths(text)
            r = hits[0] if hits else None
        if not r:
            return messagebox.showinfo("Salary Insights", "No results found.", parent=self.app)
        self.pick.set(r["title"])
        self.show(r["key"])

    # ---- the path profile
    def card(self, parent, title):
        c = card_frame(parent)
        c.pack(fill="x", padx=8, pady=6)
        ctk.CTkLabel(c, text=title, font=font(15, True), text_color=C["text"]).pack(anchor="w", padx=18, pady=(14, 6))
        return c

    def chips(self, parent, items, color=PURPLE):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=(0, 12))
        for i, it in enumerate(items):
            ctk.CTkLabel(row, text=it, font=font(12), text_color=C["text"], fg_color=C["input"], corner_radius=14,
                         padx=12, pady=4).grid(row=i // 4, column=i % 4, padx=4, pady=3, sticky="w")

    def show(self, key):
        r, prof = catalog.ALL_BY_KEY[key], catalog.PROFILES.get(key)
        self.r = r
        c = self.new_content()
        head = card_frame(c)
        head.pack(fill="x", padx=8, pady=6)
        ctk.CTkLabel(head, text=f"{r['icon']}  {r['title']}", font=font(22, True), text_color=C["text"]).pack(anchor="w", padx=18, pady=(14, 0))
        meta = t("Role-based" if r["group"] == "role" else "Skill-based") + "  •  " + t(r["category"])
        if r["detailed"]:
            meta += f"  •  {t(r['difficulty'])}  •  {r['duration']}  •  " + t("Demand") + ": " + t(prof["demand"])
        ctk.CTkLabel(head, text=meta, font=font(12), text_color=PURPLE).pack(anchor="w", padx=18)
        ctk.CTkLabel(head, text=r["desc"], font=font(13), text_color=C["muted"], wraplength=760, justify="left").pack(anchor="w", padx=18, pady=(4, 8))
        acts = ctk.CTkFrame(head, fg_color="transparent")
        acts.pack(fill="x", padx=18, pady=(0, 14))
        mine = r["title"].lower() in {n.lower() for n in self.app.db.names("career_paths", self.uid)}
        b = primary_btn(acts, "✔ In My Paths" if mine else "➕ Choose this path", None, width=170, height=36)

        def toggle():
            if r["title"].lower() in {n.lower() for n in self.app.db.names("career_paths", self.uid)}:
                if remove_path(self.app, r):
                    self.app.toast(t("Removed from My Paths."), YELLOW)
                    b.configure(text="➕ Choose this path", fg_color=PURPLE, hover_color=PURPLE_H)
            else:
                choose_path(self.app, r)
                b.configure(text="✔ In My Paths", fg_color=GREEN, hover_color=RED)
        b.configure(command=toggle)
        if mine:
            b.configure(fg_color=GREEN, hover_color=RED)
        b.pack(side="left")
        if r["detailed"]:
            ghost_btn(acts, "🎓 Start learning", lambda: self.app.navigate("learn", open_key=key), 160).pack(side="left", padx=8)
        ghost_btn(acts, "Open on roadmap.sh", lambda: webbrowser.open(r["url"]), 190).pack(side="left")

        if not r["detailed"]:
            ctk.CTkLabel(self.card(c, "What you will learn"), text="No detailed outline yet. Open the full roadmap on roadmap.sh.",
                         font=font(13), text_color=C["muted"]).pack(anchor="w", padx=18, pady=(0, 14))
            self.jobs_card(c, r["title"])
            return
        self.chips(self.card(c, "What you will learn"), [f"{i}. {t(st)}" for i, (st, _) in enumerate(r["stages"], 1)])
        two = ctk.CTkFrame(c, fg_color="transparent")
        two.pack(fill="x")
        two.grid_columnconfigure((0, 1), weight=1, uniform="x")
        for col_, (title, items) in enumerate((("Typical roles", prof["roles"]), ("Common tools", prof["tools"]))):
            box = card_frame(two)
            box.grid(row=0, column=col_, sticky="nsew", padx=8, pady=6)
            ctk.CTkLabel(box, text=t(title), font=font(15, True), text_color=C["text"]).pack(anchor="w", padx=18, pady=(14, 6))
            for it in items:
                ctk.CTkLabel(box, text="•  " + it, font=font(13), text_color=C["text"]).pack(anchor="w", padx=22, pady=1)
            ctk.CTkLabel(box, text="", height=8).pack()
        self.sal = self.card(c, "Salary estimates (USD per year)")
        self.sal_body = None
        self.region = ctk.CTkComboBox(self.sal, values=[t(n) for n, _ in catalog.REGIONS], width=240, height=34, state="readonly",
                                      fg_color=C["input"], border_color=C["border"], button_color=PURPLE,
                                      button_hover_color=PURPLE_H, text_color=C["text"], command=lambda v: self.fill_salary())
        self.region.set(t(catalog.REGIONS[0][0]))
        self.region.pack(anchor="w", padx=18, pady=(0, 8))
        self.fill_salary()
        self.jobs_card(c, prof["roles"][0])

    def fill_salary(self):
        if self.sal_body is not None:
            self.sal_body.destroy()
        key, prof = self.r["key"], catalog.PROFILES[self.r["key"]]
        region = untr(self.region.get())
        self.sal_body = ctk.CTkFrame(self.sal, fg_color="transparent")
        self.sal_body.pack(fill="x", padx=18, pady=(0, 14))
        rows = catalog.salary_rows(key, region)
        if not rows:
            ctk.CTkLabel(self.sal_body, text="Skill roadmap: salary depends on the role you combine it with.",
                         font=font(13), text_color=C["muted"]).pack(anchor="w")
            return
        top = max(r[3] for r in rows)
        for j, h in enumerate(("Level", "Min", "Avg", "Max", "")):
            ctk.CTkLabel(self.sal_body, text=t(h), font=font(12, True), text_color=C["muted"]).grid(row=0, column=j, sticky="w", padx=8)
        for i, (lvl, mn, av, mx) in enumerate(rows, 1):
            ctk.CTkLabel(self.sal_body, text=t(lvl), font=font(13, True), text_color=C["text"]).grid(row=i, column=0, sticky="w", padx=8, pady=6)
            for j, v in enumerate((mn, av, mx), 1):
                ctk.CTkLabel(self.sal_body, text=f"${v:,.0f}", font=font(13), text_color=GREEN if j == 2 else C["text"]).grid(row=i, column=j, sticky="w", padx=8)
            bar = ctk.CTkProgressBar(self.sal_body, width=200, height=8, progress_color=PURPLE, fg_color=C["input"])
            bar.set(av / top)
            bar.grid(row=i, column=4, padx=8)
        self.sal_body.grid_columnconfigure(4, weight=1)
        foot = ctk.CTkFrame(self.sal_body, fg_color="transparent")
        foot.grid(row=len(rows) + 1, column=0, columnspan=5, sticky="w", pady=(10, 0))
        ctk.CTkLabel(foot, text=f"≈ ${rows[1][2] / 12:,.0f} / " + t("month") + "  (" + t("Mid") + ")", font=font(12, True),
                     text_color=C["text"]).pack(side="left", padx=(8, 12))
        ghost_btn(foot, "Save to my salary records", lambda: self.save_salary(rows, region), 220).pack(side="left")
        ctk.CTkLabel(self.sal_body, text="Rough estimates for orientation only. Real salaries vary by company, city and skills. "
                     "You can edit your own records in My Salary Records.", font=font(11), text_color=C["muted"],
                     wraplength=700, justify="left").grid(row=len(rows) + 2, column=0, columnspan=5, sticky="w", padx=8, pady=(8, 0))

    def save_salary(self, rows, region):
        db, uid, title = self.app.db, self.uid, self.r["title"]
        have = {(x["job_title"], x["location"], x["experience"]) for x in db.list("salaries", uid)}
        added = 0
        for lvl, mn, av, mx in rows:
            if (title, region, lvl) not in have:
                db.add("salaries", uid, dict(job_title=title, location=region, experience=lvl,
                                             min_salary=int(mn), avg_salary=int(av), max_salary=int(mx)))
                added += 1
        messagebox.showinfo("Saved", t("Saved") + f": {added}", parent=self.app)

    def jobs_card(self, parent, query):
        box = self.card(parent, "Find jobs online")
        row = ctk.CTkFrame(box, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=(0, 14))
        q = entry(row, width=280)
        q.insert(0, query)
        q.pack(side="left")
        for name, _ in catalog.job_links("x"):
            primary_btn(row, name, lambda n=name: webbrowser.open(dict(catalog.job_links(q.get().strip() or query))[n]),
                        width=90, height=36).pack(side="left", padx=(8, 0))
        ctk.CTkLabel(row, text="Opens in your browser (needs internet).", font=font(11), text_color=C["muted"]).pack(side="left", padx=12)


class IdeasDialog(ctk.CTkToplevel):
    """Ready project ideas per path; one click adds an idea to the Portfolio."""

    def __init__(self, app, on_done):
        super().__init__(app)
        self.app, self.on_done = app, on_done
        self.title(t("Project Ideas"))
        self.configure(fg_color=C["card"])
        center(app, 680, 600)
        self.transient(app)
        ctk.CTkLabel(self, text="💡 Project Ideas", font=font(20, True), text_color=C["text"]).pack(anchor="w", padx=24, pady=(18, 6))
        titles = [r["title"] for r in catalog.ROADMAPS]
        self.combo = ctk.CTkComboBox(self, values=titles, width=320, height=38, state="readonly", fg_color=C["input"],
                                     border_color=C["border"], button_color=PURPLE, button_hover_color=PURPLE_H,
                                     text_color=C["text"], command=lambda v: self.render())
        self.combo.set(titles[0])
        self.combo.pack(anchor="w", padx=24)
        self.box = ctk.CTkScrollableFrame(self, fg_color=C["input"], corner_radius=10)
        self.box.pack(fill="both", expand=True, padx=24, pady=12)
        ghost_btn(self, "Close", self.destroy, 100).pack(pady=(0, 14))
        self.render()
        self.after(150, lambda: (self.lift(), self.grab_set()))

    def render(self):
        for w in self.box.winfo_children():
            w.destroy()
        r = catalog.BY_TITLE[self.combo.get().lower()]
        prof = catalog.PROFILES[r["key"]]
        have = {x["name"].lower() for x in self.app.db.list("portfolio", self.app.user["id"])}
        for name, desc in prof["ideas"]:
            row = ctk.CTkFrame(self.box, fg_color=C["card"], corner_radius=10)
            row.pack(fill="x", pady=4, padx=4)
            col_ = ctk.CTkFrame(row, fg_color="transparent")
            col_.pack(side="left", fill="x", expand=True, padx=12, pady=8)
            ctk.CTkLabel(col_, text=name, font=font(14, True), text_color=C["text"], wraplength=400, justify="left").pack(anchor="w")
            if desc:
                ctk.CTkLabel(col_, text=desc, font=font(11), text_color=C["muted"], wraplength=400, justify="left").pack(anchor="w")
            b = primary_btn(row, "Add to Portfolio", None, width=140, height=32)
            b.configure(command=lambda n=name, d=desc, b=b, r=r, p=prof: self.add(n, d, b, r, p))
            b.pack(side="right", padx=12)
            if name.lower() in have:
                b.configure(text="✔ Added", state="disabled", fg_color=GREEN)

    def add(self, name, desc, btn, r, prof):
        self.app.db.add("portfolio", self.app.user["id"], dict(name=name, description=desc or r["title"] + " project",
                        skills=", ".join(prof["tools"][:4]), link="", date=date.today().isoformat(), status="Planned"))
        btn.configure(text="✔ Added", state="disabled", fg_color=GREEN)
        self.on_done()


# ----------------------------------------------------------------- reports
class ReportsPage(ctk.CTkScrollableFrame):
    def __init__(self, app, parent):
        super().__init__(parent, fg_color="transparent")
        hdr = page_header(self, "Reports", "Statistics calculated from your saved data")
        self.app = app
        ghost_btn(hdr, "Export PDF", self.export_pdf, 130).pack(side="right")
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        grid.grid_columnconfigure((0, 1), weight=1, uniform="r")
        data = app.db.reports(app.user["id"])
        for i, (title, rows) in enumerate(data.items()):
            c = card_frame(grid)
            c.grid(row=i // 2, column=i % 2, sticky="nsew", padx=8, pady=8)
            ctk.CTkLabel(c, text=title, font=font(16, True), text_color=C["text"]).pack(anchor="w", padx=20, pady=(16, 6))
            for label, value, frac in rows:
                r = ctk.CTkFrame(c, fg_color="transparent")
                r.pack(fill="x", padx=20, pady=(6, 0))
                ctk.CTkLabel(r, text=label, font=font(13), text_color=C["muted"]).pack(side="left")
                ctk.CTkLabel(r, text=str(value), font=font(14, True), text_color=C["text"]).pack(side="right")
                if frac is not None:
                    bar = ctk.CTkProgressBar(c, height=7, progress_color=PURPLE, fg_color=C["input"])
                    fresh_bar(bar, min(max(frac, 0), 1))
                    bar.pack(fill="x", padx=20, pady=(3, 0))
            ctk.CTkLabel(c, text="", height=10).pack()


    def export_pdf(self):
        path = filedialog.asksaveasfilename(parent=self.app, defaultextension=".pdf", initialfile="CareerBridge_Reports",
                                            filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        try:
            export.write_report_pdf(path, self.app.db.reports(self.app.user["id"]))
        except ImportError:
            return messagebox.showerror("Error", "PDF export needs the 'reportlab' package. Run:  pip install reportlab", parent=self.app)
        except Exception as e:
            return messagebox.showerror("Error", t("Could not save:") + "\n" + str(e), parent=self.app)
        messagebox.showinfo("Export", "Export saved successfully.", parent=self.app)


# ---------------------------------------------------------------- settings
class SettingsPage(ctk.CTkScrollableFrame):
    def __init__(self, app, parent):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        hdr = page_header(self, "Settings", "Customize your application appearance")
        ghost_btn(hdr, "← Back to Dashboard", lambda: app.navigate("dashboard"), 160).pack(side="right")

        c = self.card("Appearance", "Choose how the application looks")
        cb = ctk.CTkComboBox(c, values=[t("Dark"), t("Light")], width=200, height=38, state="readonly", fg_color=C["input"],
                             border_color=C["border"], button_color=PURPLE, button_hover_color=PURPLE_H,
                             text_color=C["text"], command=lambda v: app.after(50, lambda: app.set_theme(untr(v))))
        cb.set(t(ctk.get_appearance_mode()))
        cb.pack(anchor="w", padx=20, pady=(4, 8))
        ctk.CTkLabel(c, text="Language", font=font(12, True), text_color=C["muted"]).pack(anchor="w", padx=20, pady=(6, 2))
        lg = ctk.CTkComboBox(c, values=["English", "العربية"], width=200, height=38, state="readonly",
                             fg_color=C["input"], border_color=C["border"], button_color=PURPLE,
                             button_hover_color=PURPLE_H, text_color=C["text"],
                             command=lambda v: app.after(50, lambda: app.set_language("ar" if v == "العربية" else "en")))
        lg.set("العربية" if get_lang() == "ar" else "English")
        lg.pack(anchor="w", padx=20, pady=(0, 18))

        c = self.card("Preferences", "Choose what happens when the program starts")
        self.rem = tk.BooleanVar(value=app.db.get_setting("reminders", "1") == "1")
        ctk.CTkCheckBox(c, text="Show deadline reminders at startup", variable=self.rem, fg_color=PURPLE,
                        hover_color=PURPLE_H, text_color=C["text"],
                        command=lambda: app.db.set_setting("reminders", "1" if self.rem.get() else "0")
                        ).pack(anchor="w", padx=20, pady=(4, 18))

        c = self.card("Automation", "Things the program does for you automatically")
        for key, label, default in (("auto_backup", "Automatic daily backup (keeps the last 7)", "1"),
                                    ("weekly_report", "Weekly progress report (PDF)", "1"),
                                    ("daily_plan", "Daily learning plan on the Dashboard", "1"),
                                    ("auto_jobs", "Fetch new jobs from the internet", "0"),
                                    ("anim", "Animations", "1")):
            var = tk.BooleanVar(value=app.db.get_setting(key, default) == "1")
            ctk.CTkSwitch(c, text=t(label), variable=var, progress_color=PURPLE, text_color=C["text"], font=font(13),
                          command=lambda k=key, v=var: self.switch(k, v)).pack(anchor="w", padx=20, pady=5)
        row = ctk.CTkFrame(c, fg_color="transparent")
        row.pack(anchor="w", padx=20, pady=(8, 4))
        ghost_btn(row, "Backup now", app.run_backup_now, 120).pack(side="left")
        ghost_btn(row, "Report now", app.run_report_now, 140).pack(side="left", padx=8)
        ghost_btn(row, "Fetch jobs now", lambda: app.fetch_jobs(app.job_queries(), manual=True), 150).pack(side="left")
        ctk.CTkLabel(c, text=automation.folder("backups") + "   |   " + automation.folder("reports"), font=font(10),
                     text_color=C["muted"], wraplength=640, justify="left").pack(anchor="w", padx=20, pady=(2, 16))

        c = self.card("Your Data", "Delete or reset what you saved")
        row = ctk.CTkFrame(c, fg_color="transparent")
        row.pack(anchor="w", padx=20, pady=(4, 6))
        ghost_btn(row, "Clear activity history", self.clear_activity, 210).pack(side="left")
        ghost_btn(row, "Delete backups & reports", self.delete_files, 230, RED).pack(side="left", padx=8)
        row = ctk.CTkFrame(c, fg_color="transparent")
        row.pack(anchor="w", padx=20, pady=(0, 18))
        danger_btn(row, "Delete all my data", self.reset_data, 190).pack(side="left")
        danger_btn(row, "Delete my account", self.delete_account, 190).pack(side="left", padx=8)

        c = self.card("Account", "Your account information")
        self.name = entry(c, width=320)
        self.name.insert(0, app.user["name"])
        ctk.CTkLabel(c, text="Full name", font=font(12, True), text_color=C["muted"]).pack(anchor="w", padx=20)
        self.name.pack(anchor="w", padx=20, pady=(2, 8))
        ctk.CTkLabel(c, text=t("Email") + ": " + app.user["email"], font=font(13), text_color=C["muted"]).pack(anchor="w", padx=20)
        row = ctk.CTkFrame(c, fg_color="transparent")
        row.pack(anchor="w", padx=20, pady=(10, 18))
        primary_btn(row, "Save Account", self.save_account, width=150).pack(side="left")
        ghost_btn(row, "Log out", app.logout, 100, RED).pack(side="left", padx=8)

        c = self.card("Change Password", "Use at least 6 characters")
        self.pw = []
        for ph in ("Current password", "New password", "Confirm new password"):
            e = entry(c, width=320, placeholder_text=ph, show="•")
            e.pack(anchor="w", padx=20, pady=4)
            self.pw.append(e)
        primary_btn(c, "Update Password", self.change_pw, width=170).pack(anchor="w", padx=20, pady=(8, 18))

        c = self.card("Database Backup", "Save a copy of your data file")
        ctk.CTkLabel(c, text=app.db.path, font=font(11), text_color=C["muted"], wraplength=640,
                     justify="left").pack(anchor="w", padx=20)
        primary_btn(c, "Backup Database", self.backup, width=170).pack(anchor="w", padx=20, pady=(10, 18))

    def card(self, title, desc):
        c = card_frame(self)
        c.pack(fill="x", padx=32, pady=8)
        ctk.CTkLabel(c, text=title, font=font(16, True), text_color=C["text"]).pack(anchor="w", padx=20, pady=(16, 0))
        ctk.CTkLabel(c, text=desc, font=font(12), text_color=C["muted"]).pack(anchor="w", padx=20, pady=(0, 8))
        return c

    def clear_activity(self):
        self.app.db.clear_activities(self.app.user["id"])
        self.app.toast(t("Activity history cleared."), YELLOW)

    def delete_files(self):
        if messagebox.askyesno("Delete backups & reports", "Delete all automatic backup and report files?", parent=self.app):
            self.app.toast(t("Files deleted:") + f" {automation.delete_generated_files()}", YELLOW)

    def reset_data(self):
        a = "Delete ALL your saved data (paths, skills, roadmaps, assessments, jobs, portfolio, salaries, progress)? Your account stays."
        if messagebox.askyesno("Delete all my data", a, parent=self.app) and \
                messagebox.askyesno("Delete all my data", "Are you absolutely sure? This cannot be undone.", parent=self.app):
            self.app.db.reset_user_data(self.app.user["id"])
            self.app.toast(t("All your data was deleted."), YELLOW)
            self.app.navigate("dashboard")

    def delete_account(self):
        if messagebox.askyesno("Delete my account", "Delete your account and everything in it? This cannot be undone.", parent=self.app) and \
                messagebox.askyesno("Delete my account", "Are you absolutely sure? This cannot be undone.", parent=self.app):
            self.app.db.delete_account(self.app.user["id"])
            self.app.user = None
            self.app.show_auth(welcome=True)

    def switch(self, key, var):
        self.app.db.set_setting(key, "1" if var.get() else "0")
        if key == "anim":
            set_anim(var.get())

    def save_account(self):
        name = self.name.get().strip()
        if not name:
            return messagebox.showerror("Invalid input", "Name cannot be empty.", parent=self.app)
        self.app.db.update_profile(self.app.user["id"], name)
        self.app.user["name"] = name
        messagebox.showinfo("Saved", "Account updated.", parent=self.app)

    def change_pw(self):
        old, new, conf = (e.get() for e in self.pw)
        if len(new) < 6:
            return messagebox.showerror("Invalid input", "New password must be at least 6 characters.", parent=self.app)
        if new != conf:
            return messagebox.showerror("Invalid input", "Passwords do not match.", parent=self.app)
        try:
            self.app.db.change_password(self.app.user["id"], old, new)
        except ValueError as e:
            return messagebox.showerror("Error", str(e), parent=self.app)
        for e in self.pw:
            e.delete(0, "end")
        messagebox.showinfo("Done", "Password changed.", parent=self.app)

    def backup(self):
        path = filedialog.asksaveasfilename(parent=self.app, defaultextension=".db", initialfile="careerbridge_backup.db",
                                            filetypes=[("SQLite database", "*.db")])
        if path:
            try:
                self.app.db.backup(path)
                messagebox.showinfo("Backup", "Backup saved successfully.", parent=self.app)
            except Exception as e:
                messagebox.showerror("Error", f"Backup failed:\n{e}", parent=self.app)


# --------------------------------------------------------------------- app
class App(ctk.CTk):
    def __init__(self, db):
        super().__init__()
        self.db, self.user, self.current, self.nav_btns = db, None, "dashboard", {}
        set_anim(db.get_setting("anim", "1") == "1")
        self._toasts, self._auto_after, self._fetching = [], None, False
        set_lang(db.get_setting("lang", "en"))
        ctk.set_appearance_mode(db.get_setting("theme", "Dark"))
        self.title("CareerBridge Desktop")
        self.geometry("1320x800")
        self.minsize(1120, 700)
        self.configure(fg_color=C["bg"])
        apply_tree_style()
        self.show_auth(welcome=True)

    def report_callback_exception(self, exc, val, tb):
        traceback.print_exception(exc, val, tb)
        messagebox.showerror("Unexpected error", f"{val}\n\nThe program will keep running.", parent=self)

    def clear(self):
        for w in self.winfo_children():
            w.destroy()

    # ---- auth
    def show_auth(self, register=False, welcome=False):
        self.clear()
        self.unbind("<Return>")
        if self._auto_after:
            self.after_cancel(self._auto_after)
            self._auto_after = None
        wrap = ctk.CTkFrame(self, fg_color=C["bg"], corner_radius=0)
        wrap.pack(fill="both", expand=True)
        bg = tk.Canvas(wrap, bg=col("bg"), highlightthickness=0)
        bg.place(relx=0, rely=0, relwidth=1, relheight=1)
        card = card_frame(wrap, width=430)
        if not welcome:
            card.place(relx=0.5, rely=0.5, anchor="center", y=55)
        self.field = ParticleField(self, bg, card, welcome=welcome, on_open=lambda: list(fields.values())[0].focus_set())
        ctk.CTkLabel(card, text="🌉", font=("Segoe UI Emoji", 40)).pack(pady=(26, 0))
        ctk.CTkLabel(card, text="CareerBridge", font=font(28, True), text_color=C["text"]).pack()
        ctk.CTkLabel(card, text="Create your account" if register else "Sign in to continue", font=font(13),
                     text_color=C["muted"]).pack(pady=(0, 14))
        fields = {}
        spec = ([("name", "Full name", False)] if register else []) + [("email", "Email", False), ("pw", "Password", True)]
        if register:
            spec.append(("pw2", "Confirm password", True))
        for k, ph, secret in spec:
            e = entry(card, width=340, placeholder_text=ph, show="•" if secret else "")
            e.pack(padx=44, pady=5)
            fields[k] = e
        msg = ctk.CTkLabel(card, text="", font=font(12), text_color=RED, wraplength=340)
        msg.pack(pady=(4, 0))

        def submit(event=None):
            v = {k: e.get().strip() if k not in ("pw", "pw2") else e.get() for k, e in fields.items()}
            try:
                if register:
                    if not v["name"]:
                        raise ValueError("Please enter your name.")
                    if not EMAIL_RE.match(v["email"]):
                        raise ValueError("Please enter a valid email address.")
                    if len(v["pw"]) < 6:
                        raise ValueError("Password must be at least 6 characters.")
                    if v["pw"] != v["pw2"]:
                        raise ValueError("Passwords do not match.")
                    user = self.db.register(v["name"], v["email"], v["pw"])
                else:
                    if not v["email"] or not v["pw"]:
                        raise ValueError("Please enter your email and password.")
                    user = self.db.login(v["email"], v["pw"])
                    if not user:
                        raise ValueError("Incorrect email or password.")
            except ValueError as e:
                msg.configure(text=str(e))
                return
            self.user = user
            self.after(10, self.start_session)

        cap_btn(card, "Create Account" if register else "Sign In", submit, bg="card", width=400, height=88, pill=(336, 44), font_size=14).pack(pady=(8, 0))
        ctk.CTkButton(card, text="Already have an account? Sign in" if register else "No account? Create one",
                      fg_color="transparent", hover_color=C["hover"], text_color=PURPLE, font=font(12),
                      command=lambda: self.show_auth(not register)).pack(pady=(0, 22))
        self.bind("<Return>", lambda e: self.field.open_hero() if self.field.hero_active else submit())
        if not welcome:
            list(fields.values())[0].focus_set()

    def start_session(self):
        self.unbind("<Return>")
        self.unbind("<Motion>")
        self.build_shell()
        self.navigate("dashboard")
        self.after(500, self.show_reminders)
        self.after(1800, self.automation_tick)

    def show_reminders(self):
        if self.user is None or self.db.get_setting("reminders", "1") != "1":
            return
        lines = []
        for r in self.db.reminders(self.user["id"]):
            try:
                days = (datetime.strptime(r["due_date"], "%Y-%m-%d").date() - date.today()).days
            except ValueError:
                continue
            txt = t("Due today") if days == 0 else (t("In {} days").format(days) if days > 0 else t("Overdue {}d").format(-days))
            lines.append(f"•  {r['name']}  ({r['due_date']})  -  {txt}")
        if lines:
            messagebox.showinfo("Deadline reminders", t("Learning plans due within 7 days or overdue:") + "\n\n" + "\n".join(lines), parent=self)

    def logout(self):
        if messagebox.askyesno("Log out", "Do you want to log out?", parent=self):
            self.user = None
            self.show_auth(welcome=True)

    # ---- shell
    def build_shell(self):
        self.clear()
        shell = ctk.CTkFrame(self, fg_color="transparent")
        shell.pack(fill="both", expand=True)
        sb = ctk.CTkFrame(shell, width=250, corner_radius=0, fg_color=C["sidebar"])
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)
        ctk.CTkFrame(shell, width=1, corner_radius=0, fg_color=C["border"]).pack(side="left", fill="y")
        self.main = ctk.CTkFrame(shell, fg_color=C["bg"], corner_radius=0)
        self.main.pack(side="left", fill="both", expand=True)
        logo = ctk.CTkFrame(sb, fg_color="transparent")
        logo.pack(fill="x", padx=18, pady=(24, 22))
        ctk.CTkLabel(logo, text="🌉", width=46, height=46, corner_radius=14, fg_color=PURPLE,
                     font=("Segoe UI Emoji", 22)).pack(side="left")
        names = ctk.CTkFrame(logo, fg_color="transparent")
        names.pack(side="left", padx=12)
        ctk.CTkLabel(names, text="CareerBridge", font=font(17, True), text_color=C["text"]).pack(anchor="w")
        ctk.CTkLabel(names, text="Career Journey Manager", font=font(10), text_color=C["muted"]).pack(anchor="w")
        self.nav_btns, self.nav_bars = {}, {}
        for key, label, icon in NAV:
            self.nav_btns[key] = self.nav_button(sb, key, label, icon, lambda k=key: self.navigate(k))
        self.nav_button(sb, "exit", "Exit", "🚪", self.quit_app, side="bottom", pady=(2, 16))
        self.nav_btns["settings"] = self.nav_button(sb, "settings", "Settings", "⚙", lambda: self.navigate("settings"), side="bottom")
        name = self.user["name"] if self.user else ""
        email = self.user["email"] if self.user else ""
        cap_btn(sb, name[:16] or "?", lambda: self.navigate("settings"), bg="sidebar", pill=(204, 56), margin=16, font_size=13,
                avatar=(name[:1] or "?").upper(), subtext=email[:26]).pack(side="bottom", padx=2, pady=(8, 2))

    def nav_button(self, parent, key, label, icon, cmd, side="top", pady=(2, 2)):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(side=side, fill="x", padx=(8, 14), pady=pady)
        bar = ctk.CTkFrame(row, width=4, height=22, corner_radius=2, fg_color="transparent")
        bar.pack(side="left", padx=(0, 6))
        self.nav_bars[key] = bar
        btn = ctk.CTkButton(row, text=f"  {icon}   {t(label)}", anchor="w", height=42, corner_radius=10, font=font(14),
                            fg_color="transparent", hover_color=C["hover"], text_color=C["muted"], command=cmd)
        btn.pack(side="left", fill="x", expand=True)
        return btn

    def highlight(self):
        for k, b in self.nav_btns.items():
            on = k == self.current
            b.configure(fg_color=C["nav_active"] if on else "transparent",
                        text_color=C["accent_text"] if on else C["muted"], hover_color=C["nav_active"] if on else C["hover"])
            self.nav_bars[k].configure(fg_color=PURPLE if on else "transparent")

    def navigate(self, key, add=False, open_key=None):
        for w in self.main.winfo_children():
            w.destroy()
        self.current = key
        self.highlight()
        # every page lives in a plain holder: the holder is what slides, so scrollable pages keep their full width
        holder = ctk.CTkFrame(self.main, fg_color="transparent", corner_radius=0)
        if key == "dashboard":
            page = DashboardPage(self, holder)
        elif key == "reports":
            page = ReportsPage(self, holder)
        elif key == "learn":
            page = LearnPage(self, holder, open_key)
        elif key == "paths":
            page = PathsPage(self, holder, add)
        elif key == "salary":
            page = SalaryPage(self, holder, open_key)
        elif key == "settings":
            page = SettingsPage(self, holder)
        else:
            page = ManagePage(self, holder, key, add)
        order = [k for k, _, _ in NAV]
        nxt = None
        if key in order:
            i = order.index(key)
            nxt = order[i + 1] if i + 1 < len(order) else "dashboard"
        if nxt and key != "dashboard":
            foot = ctk.CTkFrame(holder, fg_color="transparent")
            foot.pack(side="bottom", fill="x")
            label = next(l for k, l, _ in NAV if k == nxt)
            cap_btn(foot, t("Next") + ": " + t(label) + "  →", lambda: self.navigate(nxt), bg="bg", margin=18, font_size=13).pack(side="right", padx=20)
        page.pack(fill="both", expand=True)
        self.page = page
        self.show_page(holder)

    def show_page(self, page):
        """Slide the new page up into place (plain pack when animations are off)."""
        if not ANIM:
            page.place(x=0, y=0, relwidth=1, relheight=1)
            return
        page.place(x=0, y=22, relwidth=1, relheight=1)
        tween(page, lambda f: page.place_configure(y=int(22 * (1 - f))), 220)

    # ---- notifications
    def toast(self, text, color=PURPLE):
        try:
            f = ctk.CTkFrame(self, fg_color=C["card"], corner_radius=12, border_width=2, border_color=color)
            ctk.CTkLabel(f, text=text, font=font(13, True), text_color=C["text"], wraplength=300, justify="left").pack(padx=18, pady=12)
            y = -18 - len(self._toasts) * 76
            self._toasts.append(f)
            f.place(relx=1.0, rely=1.0, x=380, y=y, anchor="se")
            f.lift()
            tween(f, lambda p: f.place_configure(x=int(380 - 400 * p)), 380)
            self.after(4500, lambda: self._close_toast(f))
        except tk.TclError:
            pass

    def _close_toast(self, f):
        def gone():
            try:
                f.destroy()
            except tk.TclError:
                pass
            if f in self._toasts:
                self._toasts.remove(f)
        try:
            tween(f, lambda p: f.place_configure(x=int(-20 + 400 * p)), 300)
            self.after(340, gone)
        except tk.TclError:
            gone()

    # ---- automation
    def automation_tick(self):
        """Runs after login and then every 30 minutes while the program is open."""
        if self.user is None:
            return
        db, uid = self.db, self.user["id"]
        try:
            if db.get_setting("auto_backup", "1") == "1" and automation.due(db, "last_backup", 24):
                path = automation.auto_backup(db)
                automation.mark(db, "last_backup")
                self.toast(t("Automatic backup saved") + "\n" + os.path.basename(path), GREEN)
            if db.get_setting("weekly_report", "1") == "1":
                if not db.get_setting("last_report"):
                    automation.mark(db, "last_report")  # start counting the first week
                elif automation.due(db, "last_report", 24 * 7):
                    path = automation.weekly_report(db, uid)
                    automation.mark(db, "last_report")
                    self.toast(t("Weekly report saved") + "\n" + os.path.basename(path), GREEN)
            if db.get_setting("auto_jobs", "0") == "1" and automation.due(db, "last_jobs", 12):
                self.fetch_jobs(self.job_queries(), manual=False)
        except Exception as e:
            print("automation error:", e)
        self._auto_after = self.after(30 * 60 * 1000, self.automation_tick)

    def job_queries(self):
        qs = []
        for name in self.db.names("career_paths", self.user["id"]):
            r = catalog.ALL_BY_TITLE.get(name.lower())
            prof = catalog.PROFILES.get(r["key"]) if r else None
            q = prof["roles"][0] if prof else name
            if q not in qs:
                qs.append(q)
        return qs[:3] or ["developer"]

    def fetch_jobs(self, queries, manual=False):
        """Download jobs in a background thread, then save them on the main thread."""
        if self._fetching:
            return
        self._fetching = True
        res = {"jobs": [], "err": None, "done": False}
        if manual:
            self.toast(t("Fetching jobs..."), PURPLE)

        def work():
            try:
                for q in queries:
                    res["jobs"] += jobfetch.fetch(q)
            except Exception as e:
                res["err"] = str(e)
            res["done"] = True
        threading.Thread(target=work, daemon=True).start()

        def poll():
            if not res["done"]:
                self.after(400, poll)
                return
            self._fetching = False
            if self.user is None:
                return
            automation.mark(self.db, "last_jobs")
            if res["err"] and not res["jobs"]:
                if manual:
                    self.toast(t("Could not fetch jobs (check your internet)."), RED)
                return
            n = self.db.import_jobs(self.user["id"], res["jobs"])
            if n or manual:
                self.toast(f"{n} " + t("new jobs added") if n else t("Nothing new found."), GREEN if n else YELLOW)
            if n and self.current == "jobs":
                self.navigate("jobs")
        poll()

    def run_backup_now(self):
        path = automation.auto_backup(self.db)
        automation.mark(self.db, "last_backup")
        self.toast(t("Backup saved") + "\n" + os.path.basename(path), GREEN)

    def run_report_now(self):
        path = automation.weekly_report(self.db, self.user["id"])
        automation.mark(self.db, "last_report")
        self.toast(t("Report saved") + "\n" + os.path.basename(path), GREEN)

    def set_theme(self, mode):
        ctk.set_appearance_mode(mode)
        self.db.set_setting("theme", mode)
        apply_tree_style()
        self.configure(fg_color=C["bg"])
        self.build_shell()
        self.navigate("settings")

    def set_language(self, code):
        set_lang(code)
        self.db.set_setting("lang", code)
        self.build_shell()
        self.navigate("settings")

    def quit_app(self):
        if messagebox.askyesno("Exit", "Close CareerBridge?", parent=self):
            self.destroy()
