import colorsys
import math
import os
import random
import turtle

# --- Optional Background Audio (Works on PC & Pydroid 3) ---
AUDIO_READY = False
try:
    import pygame
    pygame.mixer.init()
    audio_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "the_mountain-cosmic-587576.mp3")
    if os.path.exists(audio_path):
        pygame.mixer.music.load(audio_path)
        pygame.mixer.music.set_volume(0.45)  # Soothing background level
        pygame.mixer.music.play(-1)          # Loop infinitely
        AUDIO_READY = True
except Exception:
    AUDIO_READY = False

# --- Setup Screen (Responsive for PC & Mobile) ---
screen = turtle.Screen()
screen.bgcolor("#03030b")
screen.title("Universo — Interactive Cosmic Sandbox")
screen.tracer(0)

W = screen.window_width() or 780
H = screen.window_height() or 480
if W > 850:
    W, H = 820, 520
    screen.setup(W, H)

SCALE = min(W, H) / 480.0

# --- Turtles ---
sky = turtle.Turtle(visible=False)
sky.speed(0)
sky.penup()

fx = turtle.Turtle(visible=False)
fx.speed(0)
fx.penup()

hud = turtle.Turtle(visible=False)
hud.speed(0)
hud.penup()

# --- Cosmic Themes ---
THEMES = [
    ("Solar Magenta", 0.13, 0.55, 0.72, "#fff3c4"),
    ("Cyber Cyan",    0.52, 0.35, 0.68, "#d4fcff"),
    ("Emerald Void",  0.36, 0.45, 0.58, "#e3ffdb"),
    ("Crimson Nova",  0.02, 0.22, 0.92, "#ffe0d6"),
]

state = {
    "seed": 7,
    "theme_idx": 0,
    "arms": 4,
    "tilt": 0.45,
    "angle_offset": 0.0,
    "spinning": False,
    "music_on": AUDIO_READY,
    "buttons": [],
}


def glow(h, v=1.0, sat=0.72):
    return colorsys.hsv_to_rgb(h % 1.0, sat, min(1.0, max(0.0, v)))


def transform(x, y, extra_angle=0.0):
    ca, sa = math.cos(extra_angle), math.sin(extra_angle)
    rx = x * ca - y * sa
    ry = (x * sa + y * ca) * 0.55

    ct, st = math.cos(state["tilt"]), math.sin(state["tilt"])
    sx = (rx * ct - ry * st) * SCALE
    sy = (rx * st + ry * ct) * SCALE
    return sx, sy


def draw_galaxy():
    sky.clear()
    random.seed(state["seed"])
    _, h_start, h_shift, h_dust, core_color = THEMES[state["theme_idx"]]
    rot = state["angle_offset"]

    # 1. Background Stars
    half_w, half_h = int(W * 0.48), int(H * 0.48)
    for _ in range(130):
        sky.goto(random.randint(-half_w, half_w), random.randint(-half_h, half_h))
        sky.dot(max(1, int(random.randint(1, 3) * SCALE)), "white")

    # 2. Cosmic Dust Cloud
    for _ in range(550):
        r = random.gauss(0, 115)
        a = random.uniform(0, 6.283)
        sx, sy = transform(r * math.cos(a), r * math.sin(a), rot)
        sky.goto(sx, sy)
        sky.dot(max(2, int(random.randint(2, 4) * SCALE)), glow(h_dust, 0.28))

    # 3. Spiral Arms
    arm_count = state["arms"]
    per_arm = 750
    for i in range(per_arm):
        d = i / per_arm
        for k in range(arm_count):
            a = k * (2 * math.pi / arm_count) + d * 5.5
            r = 10 + d * 275
            spread = 4 + d * 25
            x = r * math.cos(a) + random.gauss(0, spread)
            y = r * math.sin(a) + random.gauss(0, spread)
            sx, sy = transform(x, y, rot)
            sky.goto(sx, sy)
            hue = h_start - d * h_shift
            v = random.uniform(0.62, 1.0)
            sky.dot(max(2, int(random.randint(2, 4) * SCALE)), glow(hue, v))

    # 4. Galactic Core
    for _ in range(220):
        r = random.gauss(0, 25)
        a = random.uniform(0, 6.283)
        sx, sy = transform(r * math.cos(a), r * math.sin(a), rot)
        sky.goto(sx, sy)
        sky.dot(max(2, int(random.randint(2, 5) * SCALE)), glow(h_start, 0.95))

    # 5. Bright Sparkles
    for _ in range(35):
        r = random.gauss(0, 145)
        a = random.uniform(0, 6.283)
        sx, sy = transform(r * math.cos(a), r * math.sin(a), rot)
        sky.goto(sx, sy)
        sky.dot(max(4, int(random.randint(5, 7) * SCALE)), "white")

    # 6. Center Singularity
    sky.goto(0, 0)
    sky.dot(max(14, int(24 * SCALE)), core_color)
    screen.update()


def draw_hud():
    hud.clear()
    theme_name = THEMES[state["theme_idx"]][0]
    spin_label = "Spin: ON" if state["spinning"] else "Spin: OFF"
    music_label = "Music: ON" if state["music_on"] else "Music: OFF"

    # Top status bar
    hud.goto(0, H * 0.43)
    hud.color("#b8c0ff")
    info = f"Seed #{state['seed']}  |  {state['arms']} Arms  |  {theme_name}  |  Tap sky for Supernova"
    hud.write(info, align="center", font=("Arial", max(8, int(10 * SCALE)), "normal"))

    # Bottom clickable/tappable touch buttons (5 buttons spaced evenly)
    labels = [
        ("new", "[ New ]"),
        ("theme", "[ Theme ]"),
        ("spin", f"[ {spin_label} ]"),
        ("comet", "[ Comet ]"),
        ("music", f"[ {music_label} ]"),
    ]
    state["buttons"] = []
    btn_y = -H * 0.43
    spacing = W / (len(labels) + 1)

    for idx, (action, text) in enumerate(labels, start=1):
        bx = -W / 2 + idx * spacing
        hud.goto(bx, btn_y)
        hud.color("#ffffff")
        hud.write(text, align="center", font=("Arial", max(8, int(9.5 * SCALE)), "bold"))
        hit_w = spacing * 0.46
        state["buttons"].append((bx - hit_w, bx + hit_w, btn_y - 18, btn_y + 24, action))

    screen.update()


# --- Interactive Effects ---
def spawn_supernova(x, y):
    _, h_start, _, _, core_color = THEMES[state["theme_idx"]]
    for step in range(1, 5):
        fx.clear()
        for _ in range(28):
            ang = random.uniform(0, 6.283)
            dist = random.uniform(2, step * 11 * SCALE)
            fx.goto(x + math.cos(ang) * dist, y + math.sin(ang) * dist)
            fx.dot(max(2, int((6 - step) * SCALE)), glow(h_start + random.uniform(-0.08, 0.08), 1.0))
        fx.goto(x, y)
        fx.dot(max(4, int((12 - step * 2) * SCALE)), core_color)
        screen.update()
    fx.clear()
    sky.goto(x, y)
    sky.dot(max(4, int(6 * SCALE)), core_color)
    screen.update()


def launch_comet():
    start_x = -W * 0.48
    start_y = random.uniform(H * 0.1, H * 0.4)
    dx = (W * 0.96) / 18
    dy = -random.uniform(H * 0.25, H * 0.5) / 18
    trail = []

    for i in range(18):
        fx.clear()
        cx, cy = start_x + dx * i, start_y + dy * i
        trail.append((cx, cy))
        if len(trail) > 6:
            trail.pop(0)
        for idx, (tx, ty) in enumerate(trail):
            fx.goto(tx, ty)
            fx.dot(max(2, int((idx + 2) * SCALE)), glow(0.55, (idx + 1) / len(trail), 0.4))
        screen.update()
    fx.clear()
    screen.update()


# --- Actions & Event Handlers ---
def new_galaxy():
    state["seed"] = random.randint(1, 999)
    state["arms"] = random.choice([2, 3, 4, 5, 6])
    state["tilt"] = random.uniform(-0.65, 0.65)
    state["angle_offset"] = 0.0
    draw_galaxy()
    draw_hud()


def next_theme():
    state["theme_idx"] = (state["theme_idx"] + 1) % len(THEMES)
    draw_galaxy()
    draw_hud()


def toggle_spin():
    state["spinning"] = not state["spinning"]
    draw_hud()
    if state["spinning"]:
        spin_loop()


def toggle_music():
    if not AUDIO_READY:
        return
    state["music_on"] = not state["music_on"]
    if state["music_on"]:
        pygame.mixer.music.unpause()
    else:
        pygame.mixer.music.pause()
    draw_hud()


def spin_loop():
    if not state["spinning"]:
        return
    state["angle_offset"] = (state["angle_offset"] + 0.07) % (2 * math.pi)
    draw_galaxy()
    screen.ontimer(spin_loop, 60)


def handle_tap(x, y):
    for x1, x2, y1, y2, action in state["buttons"]:
        if x1 <= x <= x2 and y1 <= y <= y2:
            if action == "new":
                new_galaxy()
            elif action == "theme":
                next_theme()
            elif action == "spin":
                toggle_spin()
            elif action == "comet":
                launch_comet()
            elif action == "music":
                toggle_music()
            return
    spawn_supernova(x, y)


# Bind both Touch/Mouse and Desktop Keyboard
screen.onscreenclick(handle_tap)
screen.listen()
screen.onkey(new_galaxy, "space")
screen.onkey(next_theme, "c")
screen.onkey(toggle_spin, "s")
screen.onkey(launch_comet, "m")
screen.onkey(toggle_music, "v")

# Initial Render
draw_galaxy()
draw_hud()
turtle.done()
