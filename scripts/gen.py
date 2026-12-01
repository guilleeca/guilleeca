"""Genera los SVG del perfil de GitHub (estilo "control de misión").

Uso:  python scripts/gen.py      -> escribe todo en assets/
Edita los textos y listas de la sección DATOS y vuelve a ejecutar.
"""
import math
import os
import random
import re

OUT = os.environ.get("OUT_DIR", "assets")

# ───────────────────────── DATOS ─────────────────────────
NOMBRE = ("GUILLERMO", "CAMINERO ARAUS")
ROL = "INGENIERÍA Y SISTEMAS DE DATOS"
CENTRO = "ETSIT · UPM · MADRID"
INTERESES = ["DATA ENGINEERING", "STREAMING", "MACHINE LEARNING", "CLOUD"]
LEMA = "Datos en órbita, decisiones en tierra."

LINKS = [  # (archivo, canal, título, acción)
    ("link-linkedin", "UPLINK · 01", "LINKEDIN", "CONECTAR"),
    ("link-email", "UPLINK · 02", "EMAIL", "ESCRIBIR"),
]

SECCIONES = [  # (archivo, número, título)
    ("sec-about", "01", "SOBRE MÍ"),
    ("sec-work", "02", "PROYECTOS DESTACADOS"),
    ("sec-projects", "03", "PROYECTOS"),
    ("sec-stack", "04", "STACK"),
]

PROYECTOS = [  # (estado, nombre, descripción, tecnologías, año)
    ("EN CURSO", "TFG · xG-Baloncesto",
     "Calidad de tiro (expected goals) en NBA y Euroliga · privado",
     "SCIKIT-LEARN · CLUSTERING", "26/27"),
    ("CONTRIBUTOR", "Vigia",
     "Radar de anomalías en ventas diarias · IndesIAhack 2026",
     "XGBOOST · DATABRICKS · GENAI", "2026"),
    ("CONTRIBUTOR", "multimodal-analyst-assistant",
     "Gestos, pipeline por sedes y agente LLM para datos de VTC",
     "KAFKA · SPARK · FASTAPI · LLM", "2026"),
    ("PÚBLICO", "Flight-Delay-Streaming-Pipeline",
     "Predicción de retrasos de vuelos en tiempo real sobre Kubernetes",
     "KAFKA · SPARK · CASSANDRA", "2026"),
    ("PÚBLICO", "Traduccion-Imagenes-Satelitales",
     "Traducción bidireccional satélite ⇄ mapa con GANs condicionales",
     "PYTORCH · U-NET · PATCHGAN", "2026"),
    ("PÚBLICO", "Hybrid",
     "App de entrenamiento para gimnasio y rutas · web y Android",
     "WEB · ANDROID", "2026"),
]

STACK = [
    ("DATOS", ["SQL", "PostgreSQL", "MongoDB", "Cassandra", "Apache Iceberg", "MinIO"]),
    ("STREAMING", ["Apache Kafka", "Apache Spark", "Spark Streaming"]),
    ("ML & IA", ["PyTorch", "scikit-learn", "XGBoost", "Spark MLlib", "MLflow", "GANs"]),
    ("OPS", ["Docker", "Kubernetes", "Airflow", "Databricks", "Grafana"]),
    ("CÓDIGO", ["Python", "Scala", "Pandas", "NumPy", "Flask", "JavaScript"]),
    ("TOOLS", ["Git", "Linux", "Jupyter", "Google Colab"]),
]

COORD = "40.45° N · 3.73° W"

# ───────────────────────── ESTILO ─────────────────────────
BG = "#060A12"; PANEL = "#09101D"; LINE = "#1A2A44"; GRID = "#0E1830"
TXT = "#E8EEF8"; MUT = "#7F93B5"; DIM = "#4A5B7A"
BLUE = "#3D8BFF"; CYAN = "#5CE1FF"; INK = "#04101F"
SANS = "'Inter','Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','Cascadia Mono','SF Mono',Consolas,'Courier New',monospace"
W = 840


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, body, extra_defs=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".8" fill="{LINE}"/></pattern>
{extra_defs}</defs>
{body}</svg>'''


def t(x, y, s, size=12, fill=MUT, font=MONO, weight=400, ls=0, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" letter-spacing="{ls}" text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def brackets(x, y, w, h, l=14, col=DIM):
    p = (f"M{x} {y+l}V{y}H{x+l} M{x+w-l} {y}H{x+w}V{y+l} "
         f"M{x+w} {y+h-l}V{y+h}H{x+w-l} M{x+l} {y+h}H{x}V{y+h-l}")
    return f'<path d="{p}" fill="none" stroke="{col}" stroke-width="1.5"/>'


def panel(w, h, dots=False):
    s = f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="6" fill="{PANEL}" stroke="{LINE}"/>'
    if dots:
        s += f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="6" fill="url(#dots)" opacity=".7"/>'
    return s + brackets(10, 10, w - 20, h - 20)


def chip(x, y, s, size=11, fill=BLUE, txt=INK, pad=8):
    w = len(s) * size * 0.66 + pad * 2
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{size+9}" rx="2" fill="{fill}"/>'
            + t(x + pad, y + size + 3, s, size, txt, MONO, 700, 1)), w


def save(name, content):
    with open(f"{OUT}/{name}.svg", "w", encoding="utf-8") as f:
        f.write(content)


# ───────────── globo (proyección ortográfica) ─────────────
def ortho(lat, lon, cx, cy, r, lon0=-25, lat0=22):
    la, lo, la0, lo0 = map(math.radians, (lat, lon, lat0, lon0))
    x = math.cos(la) * math.sin(lo - lo0)
    y = math.cos(la0) * math.sin(la) - math.sin(la0) * math.cos(la) * math.cos(lo - lo0)
    z = math.sin(la0) * math.sin(la) + math.cos(la0) * math.cos(la) * math.cos(lo - lo0)
    return cx + r * x, cy - r * y, z


def polyline(points, cx, cy, r, **kw):
    segs, cur = [], []
    for lat, lon in points:
        x, y, z = ortho(lat, lon, cx, cy, r, **kw)
        if z > 0:
            cur.append(f"{x:.1f},{y:.1f}")
        elif cur:
            segs.append(cur); cur = []
    if cur:
        segs.append(cur)
    return ["M" + " L".join(s) for s in segs if len(s) > 1]


def globe(cx, cy, r):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{INK}" stroke="{LINE}" stroke-width="1.2"/>'
    d = []
    for lat in range(-60, 61, 20):
        d += polyline([(lat, lo) for lo in range(-180, 181, 4)], cx, cy, r)
    for lon in range(-180, 180, 20):
        d += polyline([(la, lon) for la in range(-90, 91, 4)], cx, cy, r)
    s += f'<path d="{" ".join(d)}" fill="none" stroke="#1C3358" stroke-width=".8"/>'
    eq = polyline([(0, lo) for lo in range(-180, 181, 3)], cx, cy, r)
    s += f'<path d="{" ".join(eq)}" fill="none" stroke="{BLUE}" stroke-width="1" opacity=".55"/>'
    # puntos de "tierra" pseudo-aleatorios
    rnd = random.Random(7)
    dots = ""
    for _ in range(520):
        lat, lon = rnd.uniform(-70, 75), rnd.uniform(-180, 180)
        blob = math.sin(math.radians(lon * 2.1)) + math.cos(math.radians(lat * 3.3 + lon))
        if blob < 0.55:
            continue
        x, y, z = ortho(lat, lon, cx, cy, r)
        if z > 0.08:
            dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.6+z*0.7:.2f}" fill="{MUT}" opacity="{0.25+z*0.45:.2f}"/>'
    return s + dots


# ───────────────────────── CABECERA ─────────────────────────
def header():
    H = 340
    gx, gy, gr = 640, 165, 118
    b = panel(W, H, dots=True)
    b += globe(gx, gy, gr)
    # órbitas
    orbit = f"M{gx-gr-58},{gy} a{gr+58},40 -18 1,0 {2*(gr+58)},0 a{gr+58},40 -18 1,0 {-2*(gr+58)},0"
    b += (f'<g transform="rotate(-18 {gx} {gy})"><ellipse cx="{gx}" cy="{gy}" rx="{gr+58}" ry="40" fill="none" '
          f'stroke="{BLUE}" stroke-width="1" stroke-dasharray="3 5" opacity=".8"/>'
          f'<ellipse cx="{gx}" cy="{gy}" rx="{gr+30}" ry="{gr+30}" fill="none" stroke="{LINE}" stroke-dasharray="1 7"/></g>')
    b += (f'<g transform="rotate(-18 {gx} {gy})"><g>'
          f'<rect x="-7" y="-3" width="14" height="6" fill="{CYAN}"/><rect x="-16" y="-2" width="7" height="4" fill="{BLUE}"/>'
          f'<rect x="9" y="-2" width="7" height="4" fill="{BLUE}"/><circle r="12" fill="none" stroke="{CYAN}" opacity=".5">'
          f'<animate attributeName="r" values="6;16;6" dur="2.4s" repeatCount="indefinite"/>'
          f'<animate attributeName="opacity" values=".8;0;.8" dur="2.4s" repeatCount="indefinite"/></circle>'
          f'<animateMotion dur="14s" repeatCount="indefinite" path="M{gx+gr+58},{gy} A{gr+58},40 0 1,1 {gx-gr-58},{gy} A{gr+58},40 0 1,1 {gx+gr+58},{gy}"/>'
          f'</g></g>')
    # estación de tierra (Madrid)
    mx, my, _ = ortho(40.45, -3.73, gx, gy, gr)
    b += (f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="3.5" fill="{CYAN}"/>'
          f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="4" fill="none" stroke="{CYAN}">'
          f'<animate attributeName="r" values="4;18" dur="2s" repeatCount="indefinite"/>'
          f'<animate attributeName="opacity" values="1;0" dur="2s" repeatCount="indefinite"/></circle>'
          f'<path d="M{mx:.1f},{my:.1f} L{mx+44:.1f},{my-46:.1f} H{mx+92:.1f}" fill="none" stroke="{CYAN}" stroke-width="1"/>')
    b += t(mx + 50, my - 52, "GS-MAD", 10, CYAN, MONO, 700, 1.5)
    # escala / metadatos derecha
    b += t(W - 34, 40, "TRACKING · LEO 550 KM", 9, DIM, MONO, 400, 1.5, "end")
    b += f'<path d="M{W-150} 52 H{W-34} M{W-150} 48 V56 M{W-92} 50 V54 M{W-34} 48 V56" stroke="{DIM}"/>'
    # bloque de texto izquierda
    c, cw = chip(40, 38, "SAT-01")
    b += c + t(40 + cw + 10, 52, "MISSION CONTROL · DATA SYSTEMS", 9, MUT, MONO, 400, 1.5)
    b += t(38, 112, NOMBRE[0], 46, TXT, SANS, 800, 1)
    b += t(38, 162, NOMBRE[1], 46, TXT, SANS, 800, 1)
    b += f'<rect x="40" y="180" width="44" height="4" fill="url(#g)"/>'
    b += t(40, 214, ROL, 15, TXT, SANS, 700, 2.4)
    b += t(40, 236, CENTRO, 11, MUT, MONO, 400, 2)
    x = 40
    for it in INTERESES:
        b += f'<rect x="{x}" y="256" width="6" height="6" fill="{BLUE}"/>'
        b += t(x + 12, 263, it, 9.5, MUT, MONO, 400, 1.2)
        x += 12 + len(it) * 7.0 + 16
    b += f'<line x1="30" y1="{H-46}" x2="{W-30}" y2="{H-46}" stroke="{LINE}"/>'
    b += t(40, H - 24, f"GS {COORD} · SIGNAL NOMINAL", 9, DIM, MONO, 400, 1.5)
    b += t(W - 34, H - 22, LEMA, 13, TXT, SANS, 500, 0, "end", 'font-style="italic"')
    return svg(W, H, b)


# ───────────────────────── BOTONES ─────────────────────────
def link_btn(canal, titulo, accion, seed):
    w, h = 380, 112
    b = (f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="10" fill="{PANEL}" stroke="{LINE}" stroke-width="1.5"/>'
         f'<rect x="7" y="7" width="{w-14}" height="{h-14}" rx="6" fill="none" stroke="{GRID}"/>')
    c, _ = chip(22, 20, canal, 11)
    b += c
    # radar
    rx, ry, rr = 70, 72, 22
    b += (f'<circle cx="{rx}" cy="{ry}" r="{rr}" fill="{INK}" stroke="{LINE}"/>'
          f'<circle cx="{rx}" cy="{ry}" r="{rr*0.55:.1f}" fill="none" stroke="{LINE}"/>'
          f'<path d="M{rx-rr} {ry}H{rx+rr}M{rx} {ry-rr}V{ry+rr}" stroke="{LINE}"/>'
          f'<g><path d="M{rx},{ry} L{rx+rr},{ry} A{rr},{rr} 0 0,0 {rx+rr*0.7:.1f},{ry-rr*0.7:.1f} Z" fill="{BLUE}" opacity=".45"/>'
          f'<animateTransform attributeName="transform" type="rotate" from="0 {rx} {ry}" to="-360 {rx} {ry}" dur="3s" repeatCount="indefinite"/></g>'
          f'<circle cx="{rx+9}" cy="{ry-8}" r="2.5" fill="{CYAN}"><animate attributeName="opacity" values="1;.2;1" dur="3s" repeatCount="indefinite"/></circle>')
    # barras de señal
    rnd = random.Random(seed)
    for i in range(9):
        hh = 6 + rnd.random() * 22
        b += (f'<rect x="{112+i*7}" y="{72-hh/2:.1f}" width="3" height="{hh:.1f}" fill="{MUT}">'
              f'<animate attributeName="height" values="{hh:.1f};{hh*0.35:.1f};{hh:.1f}" dur="{1.2+rnd.random():.2f}s" repeatCount="indefinite"/>'
              f'<animate attributeName="y" values="{72-hh/2:.1f};{72-hh*0.175:.1f};{72-hh/2:.1f}" dur="{1.2+rnd.random():.2f}s" repeatCount="indefinite"/></rect>')
    b += t(w - 24, 66, titulo, 30, TXT, SANS, 800, 2, "end")
    b += t(w - 24, 92, accion + "  ▸", 12, CYAN, MONO, 700, 2.5, "end")
    b += f'<circle cx="{w-22}" cy="22" r="4" fill="{CYAN}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
    b += t(w - 34, 26, "LIVE", 9, MUT, MONO, 700, 1.5, "end")
    return svg(w, h, b)


# ───────────────────── TÍTULOS DE SECCIÓN ─────────────────────
def section(num, titulo):
    h = 64
    b = f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="4" fill="{PANEL}" stroke="{LINE}"/>'
    b += f'<rect x="22" y="18" width="30" height="4" fill="{TXT}"/><rect x="56" y="18" width="16" height="4" fill="{DIM}"/>'
    c, cw = chip(22, 30, num, 12)
    b += c
    tx = 22 + cw + 12
    b += t(tx, 47, titulo, 24, TXT, SANS, 800, 1.5)
    start = tx + len(titulo) * 17.5 + 24
    ticks = "".join(f"M{x} 40V{44 if (x//6)%5 else 37}" for x in range(int(start), W - 210, 6))
    b += f'<path d="{ticks}" stroke="{DIM}" stroke-width="1"/>'
    b += t(W - 26, 28, f"SECTOR {num}", 9, DIM, MONO, 400, 1.5, "end")
    b += t(W - 26, 44, COORD, 9, DIM, MONO, 400, 1.2, "end")
    return svg(W, h, b)


# ─────────────────────────── DIVISOR ───────────────────────────
def divider(seed):
    h = 70
    rnd = random.Random(seed)
    amp, ph, per = 18 + rnd.random() * 6, rnd.random() * 6.28, 1.3 + rnd.random() * 0.6
    b = f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="4" fill="{BG}" stroke="{GRID}"/>'
    grid = "".join(f"M{x} 22V60" for x in range(28, W - 20, 40)) + "".join(f"M24 {y}H{W-24}" for y in (22, 41, 60))
    b += f'<path d="{grid}" stroke="{GRID}"/>'
    pts = [(x, 41 - amp * math.sin(per * 2 * math.pi * (x - 24) / (W - 48) + ph)) for x in range(24, W - 23, 4)]
    d = "M" + " L".join(f"{x},{y:.1f}" for x, y in pts)
    b += f'<path d="{d}" fill="none" stroke="{BLUE}" stroke-width="1.4" opacity=".85"/>'
    b += (f'<circle r="3.5" fill="{CYAN}"><animateMotion dur="9s" repeatCount="indefinite" path="{d}"/></circle>')
    b += t(26, 15, "GROUND TRACK · ÓRBITA " + str(seed), 8.5, DIM, MONO, 400, 1.5)
    b += t(W - 26, 15, f"T+{seed*94:04d} S", 8.5, DIM, MONO, 400, 1.5, "end")
    return svg(W, h, b)


# ─────────────────────────── SOBRE MÍ ───────────────────────────
SOBRE_MI = [  # cada línea: lista de (texto, negrita)
    [("Estudiante de ", 0), ("Ingeniería y Sistemas de Datos", 1), (" en la ", 0), ("ETSIT-UPM", 1), (".", 0)],
    [],
    [("Me muevo entre ", 0), ("ingeniería de datos", 1), (", ", 0), ("streaming", 1), (",", 0)],
    [("machine learning", 1), (" y ", 0), ("cloud", 1), (": sistemas que llevan el dato", 0)],
    [("desde que se genera hasta que se convierte en decisión.", 0)],
    [],
    [("Ahora mismo, en órbita con mi ", 0), ("TFG", 1), (": un modelo de", 0)],
    [("calidad de tiro (", 0), ("xG", 1), (") para baloncesto.", 0)],
]
FICHA = [("GRADO", "Ing. y Sistemas de Datos"), ("CENTRO", "ETSIT · UPM"), ("BASE", "Madrid"),
         ("FOCO", "Data Eng · ML · Cloud"), ("ESTADO", "TFG en curso")]


def about():
    h = 316
    b = f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="6" fill="{PANEL}" stroke="{LINE}"/>' + brackets(10, 10, W - 20, h - 20)
    c, cw = chip(28, 28, "PERFIL", 11)
    b += c + t(28 + cw + 10, 42, "OPERADOR · GUILLERMO CAMINERO", 10, MUT, MONO, 400, 1.5)
    y = 100
    for line in SOBRE_MI:
        if line:
            b += f'<text x="28" y="{y}" font-family="{SANS}" font-size="15.5" fill="{MUT}" xml:space="preserve">'
            for txt, bold in line:
                b += f'<tspan font-weight="700" fill="{TXT}">{esc(txt)}</tspan>' if bold else esc(txt)
            b += "</text>"
        y += 24 if line else 14
    # ficha
    fx, fy, fw = 540, 64, W - 540 - 28
    b += f'<rect x="{fx}" y="{fy}" width="{fw}" height="{h-fy-30}" rx="4" fill="{INK}" stroke="{LINE}"/>'
    b += t(fx + 16, fy + 24, "FICHA TÉCNICA", 9, DIM, MONO, 400, 1.5)
    for i, (k, v) in enumerate(FICHA):
        ry = fy + 54 + i * 36
        b += f'<line x1="{fx+16}" y1="{ry-22}" x2="{fx+fw-16}" y2="{ry-22}" stroke="{GRID}"/>'
        b += t(fx + 16, ry, k, 9.5, BLUE, MONO, 700, 1.5)
        if k == "ESTADO":
            b += (f'<circle cx="{fx+96}" cy="{ry-4}" r="4" fill="{CYAN}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>')
            b += t(fx + 108, ry, v, 13, TXT, SANS, 600, 0)
        else:
            b += t(fx + 90, ry, v, 13, TXT, SANS, 600, 0)
    return svg(W, h, b)


# ─────────────────────── MISIONES DESTACADAS ───────────────────────
def card_frame(w, h, tag, meta):
    b = f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="6" fill="{PANEL}" stroke="{LINE}"/>'
    b += brackets(10, 10, w - 20, h - 20)
    c, cw = chip(28, 28, tag, 11)
    return b + c + t(28 + cw + 10, 42, meta, 10, MUT, MONO, 400, 1.5)


def work_flight():
    w, h = 410, 470
    b = card_frame(w, h, "PRJ-03", "2026 · STREAMING")
    mx, my, mw, mh = 28, 64, w - 56, 200
    b += f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" fill="{INK}" stroke="{LINE}"/>'
    g = "".join(f"M{x} {my}V{my+mh}" for x in range(mx + 25, mx + mw, 25))
    g += "".join(f"M{mx} {y}H{mx+mw}" for y in range(my + 25, my + mh, 25))
    b += f'<path d="{g}" stroke="{GRID}"/>'
    rnd = random.Random(3)
    for _ in range(170):
        x, y = rnd.uniform(mx + 6, mx + mw - 6), rnd.uniform(my + 6, my + mh - 6)
        if math.sin(x / 31) + math.cos(y / 23) > 0.4:
            b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r=".9" fill="{DIM}"/>'
    ox, oy, dx, dy = mx + 54, my + 150, mx + mw - 56, my + 70
    route = f"M{ox},{oy} Q{(ox+dx)/2},{my-10} {dx},{dy}"
    b += f'<path d="{route}" fill="none" stroke="{TXT}" stroke-width="1.3" stroke-dasharray="5 5" opacity=".75"/>'
    b += (f'<g><path d="M-7,-4 L8,0 L-7,4 L-4,0 Z" fill="{CYAN}"/>'
          f'<animateMotion dur="6s" repeatCount="indefinite" rotate="auto" path="{route}"/></g>')
    for x, y, lab in ((ox, oy, "ORIGEN"), (dx, dy, "DESTINO")):
        b += f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="{BLUE}" stroke-width="1.8"/><circle cx="{x}" cy="{y}" r="3.5" fill="{BLUE}"/>'
        b += t(x, y + 26, lab, 10, TXT, MONO, 700, 1.5, "middle")
    cc, cw = chip(dx - 120, dy - 52, "RETRASO PREDICHO", 9.5, CYAN)
    b += cc + f'<path d="M{dx-120+cw/2:.0f},{dy-33} L{dx-6},{dy-8}" stroke="{CYAN}"/>'
    # pipeline
    py = 312
    nodes = [("KAFKA", mx + 18), ("SPARK", w / 2), ("CASSANDRA", mx + mw - 18)]
    b += f'<line x1="{nodes[0][1]}" y1="{py}" x2="{nodes[-1][1]}" y2="{py}" stroke="{DIM}"/>'
    b += (f'<circle r="3" fill="{CYAN}"><animate attributeName="cx" values="{nodes[0][1]};{nodes[-1][1]}" dur="2.5s" repeatCount="indefinite"/>'
          f'<animate attributeName="cy" values="{py};{py}" dur="2.5s" repeatCount="indefinite"/></circle>')
    for lab, x in nodes:
        b += f'<rect x="{x-8}" y="{py-8}" width="16" height="16" fill="{PANEL}" stroke="{TXT}" stroke-width="1.4"/><rect x="{x-3}" y="{py-3}" width="6" height="6" fill="{BLUE}"/>'
        b += t(x, py - 18, lab, 10, MUT, MONO, 400, 1.5, "middle")
    b += t(28, 372, "RETRASOS DE VUELOS", 26, TXT, SANS, 800, 1)
    b += t(28, 402, "EN TIEMPO REAL", 26, TXT, SANS, 800, 1)
    b += t(28, 436, "ICEBERG · MLFLOW · AIRFLOW · K8S", 10, MUT, MONO, 400, 1.2)
    b += f'<rect x="{w-28-104}" y="420" width="104" height="26" rx="3" fill="none" stroke="{CYAN}"/>' + t(w - 28 - 52, 437, "VER REPO ↗", 10, CYAN, MONO, 700, 1.2, "middle")
    return svg(w, h, b)


def work_pix2pix():
    w, h = 410, 470
    b = card_frame(w, h, "PRJ-04", "2026 · DEEP LEARNING")
    mx, my, tw, th = 28, 64, 160, 186
    rnd = random.Random(11)
    roads_v = [mx + 40, mx + 105]
    roads_h = [my + 55, my + 130, my + 172]
    # tesela satélite (izquierda)
    s = f'<rect x="{mx}" y="{my}" width="{tw}" height="{th}" fill="#0B1424"/>'
    for i in range(10):
        for j in range(12):
            v = rnd.random()
            col = ["#0F1E36", "#13284A", "#0C1A2F", "#18325A", "#1D3A66"][int(v * 5)]
            s += f'<rect x="{mx+i*16}" y="{my+j*th/12:.1f}" width="16" height="{th/12+0.1:.1f}" fill="{col}"/>'
    for x in roads_v:
        s += f'<rect x="{x-3}" y="{my}" width="6" height="{th}" fill="#2A3F5E"/>'
    for y in roads_h:
        s += f'<rect x="{mx}" y="{y-3}" width="{tw}" height="6" fill="#2A3F5E"/>'
    b += s
    # tesela mapa (derecha)
    ox = w - 28 - tw
    m = f'<rect x="{ox}" y="{my}" width="{tw}" height="{th}" fill="{INK}" stroke="{LINE}"/>'
    blocks_x = [0] + [x - mx for x in roads_v] + [tw]
    blocks_y = [0] + [y - my for y in roads_h] + [th]
    for i in range(len(blocks_x) - 1):
        for j in range(len(blocks_y) - 1):
            x0, x1 = blocks_x[i] + 7, blocks_x[i + 1] - 7
            y0, y1 = blocks_y[j] + 7, blocks_y[j + 1] - 7
            if x1 - x0 > 8 and y1 - y0 > 8:
                m += f'<rect x="{ox+x0}" y="{my+y0}" width="{x1-x0}" height="{y1-y0}" fill="none" stroke="{DIM}" stroke-width=".8"/>'
    for x in roads_v:
        m += f'<line x1="{ox+x-mx}" y1="{my}" x2="{ox+x-mx}" y2="{my+th}" stroke="{CYAN}" stroke-width="2"/>'
    for y in roads_h:
        m += f'<line x1="{ox}" y1="{y}" x2="{ox+tw}" y2="{y}" stroke="{CYAN}" stroke-width="2"/>'
    b += m
    # línea de escaneo
    b += (f'<rect x="{mx}" y="{my}" width="{tw}" height="2" fill="{CYAN}" opacity=".7">'
          f'<animate attributeName="y" values="{my};{my+th-2};{my}" dur="4s" repeatCount="indefinite"/></rect>')
    cx = w / 2
    b += f'<circle cx="{cx}" cy="{my+th/2}" r="15" fill="{PANEL}" stroke="{BLUE}" stroke-width="1.5"/>'
    b += t(cx, my + th / 2 + 5, "⇄", 15, CYAN, SANS, 700, 0, "middle")
    b += t(mx, my + th + 20, "A · SATÉLITE", 10, MUT, MONO, 400, 1.5)
    b += t(ox + tw, my + th + 20, "B · MAPA", 10, MUT, MONO, 400, 1.5, "end")
    # arquitectura
    py = 312
    labs = [("U-NET", mx + 18), ("cGAN", w / 2), ("PATCHGAN", w - 46)]
    b += f'<line x1="{labs[0][1]}" y1="{py}" x2="{labs[-1][1]}" y2="{py}" stroke="{DIM}"/>'
    for lab, x in labs:
        b += f'<rect x="{x-8}" y="{py-8}" width="16" height="16" fill="{PANEL}" stroke="{TXT}" stroke-width="1.4"/><rect x="{x-3}" y="{py-3}" width="6" height="6" fill="{BLUE}"/>'
        b += t(x, py - 18, lab, 10, MUT, MONO, 400, 1.5, "middle")
    b += t(28, 372, "SATÉLITE ⇄ MAPA", 26, TXT, SANS, 800, 1)
    b += t(28, 402, "CON GANs", 26, TXT, SANS, 800, 1)
    b += t(28, 436, "PYTORCH · PIX2PIX · A→B · B→A", 10, MUT, MONO, 400, 1.2)
    b += f'<rect x="{w-28-104}" y="420" width="104" height="26" rx="3" fill="none" stroke="{CYAN}"/>' + t(w - 28 - 52, 437, "VER REPO ↗", 10, CYAN, MONO, 700, 1.2, "middle")
    return svg(w, h, b)


def mini_pipeline(w, py, labs):
    b = f'<line x1="{labs[0][1]}" y1="{py}" x2="{labs[-1][1]}" y2="{py}" stroke="{DIM}"/>'
    for lab, x in labs:
        b += f'<rect x="{x-8}" y="{py-8}" width="16" height="16" fill="{PANEL}" stroke="{TXT}" stroke-width="1.4"/><rect x="{x-3}" y="{py-3}" width="6" height="6" fill="{BLUE}"/>'
        b += t(x, py - 18, lab, 10, MUT, MONO, 400, 1.5, "middle")
    return b


def work_tfg():
    w, h = 410, 470
    b = card_frame(w, h, "PRJ-01", "TFG · 2026/27")
    cc, cw = chip(w - 28 - 118, 28, "EN CURSO", 10.5, CYAN)
    b += cc.replace(f'fill="{CYAN}"', f'fill="{CYAN}"><animate attributeName="opacity" values="1;.55;1" dur="1.6s" repeatCount="indefinite"/></rect><rect width="0" height="0" fill="{CYAN}"', 1)
    mx, my, mw, mh = 28, 64, w - 56, 200
    b += f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" fill="{INK}" stroke="{LINE}"/>'
    # media pista (canasta abajo)
    cx, by = mx + mw / 2, my + mh - 22
    S = 1.55
    b += f'<g fill="none" stroke="{DIM}" stroke-width="1.2">'
    b += f'<rect x="{cx-49*S/2:.1f}" y="{by-58*S/1.0*0.95:.1f}" width="{49*S:.1f}" height="{58*S*0.95:.1f}"/>'
    b += f'<path d="M{cx-66*S:.1f},{my+mh} V{by-40} A{66*S:.1f},{66*S:.1f} 0 0,1 {cx+66*S:.1f},{by-40} V{my+mh}"/>'
    b += f'<circle cx="{cx}" cy="{by-58*S*0.95:.1f}" r="{18*S:.1f}"/>'
    b += f'</g><circle cx="{cx}" cy="{by}" r="5" fill="none" stroke="{TXT}" stroke-width="1.5"/><line x1="{cx-14}" y1="{by+8}" x2="{cx+14}" y2="{by+8}" stroke="{TXT}" stroke-width="2"/>'
    rnd = random.Random(21)
    dots = ""
    for _ in range(110):
        ang = rnd.uniform(math.pi * 1.02, math.pi * 1.98)
        dist = abs(rnd.gauss(0, 1)) * 55 + rnd.choice([0, 0, 95, 105])
        x, y = cx + math.cos(ang) * dist, by + math.sin(ang) * dist
        if not (mx + 4 < x < mx + mw - 4 and my + 4 < y < by + 4):
            continue
        xg = max(0.05, 1 - dist / 125)
        col = CYAN if xg > 0.55 else (BLUE if xg > 0.3 else DIM)
        dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{2+xg*2:.1f}" fill="{col}" opacity="{0.45+xg*0.5:.2f}"/>'
    b += dots
    b += (f'<circle cx="{cx}" cy="{by}" r="0" fill="none" stroke="{CYAN}"><animate attributeName="r" values="4;120" dur="3s" repeatCount="indefinite"/>'
          f'<animate attributeName="opacity" values=".7;0" dur="3s" repeatCount="indefinite"/></circle>')
    lx = mx + mw - 92
    for k, (col, lab) in enumerate(((CYAN, "xG ALTO"), (BLUE, "xG MEDIO"), (DIM, "xG BAJO"))):
        b += f'<circle cx="{lx}" cy="{my+18+k*15}" r="3.5" fill="{col}"/>' + t(lx + 9, my + 22 + k * 15, lab, 8.5, MUT, MONO, 400, 1)
    b += mini_pipeline(w, 312, [("NBA · EL", mx + 18), ("PERFILES", w / 2), ("xG JUGADOR", w - 46)])
    b += t(28, 372, "CALIDAD DE TIRO", 26, TXT, SANS, 800, 1)
    b += t(28, 402, "xG EN BALONCESTO", 26, TXT, SANS, 800, 1)
    b += t(28, 436, "CLUSTERING · TRANSFER LEARNING · WEB", 10, MUT, MONO, 400, 1.2)
    b += t(w - 28, 436, "PRIVADO", 10, BLUE, MONO, 700, 1.5, "end")
    return svg(w, h, b)


def work_vigia():
    w, h = 410, 470
    b = card_frame(w, h, "PRJ-02", "INDESIAHACK 2026")
    b += f'<rect x="{w-28-120}" y="28" width="120" height="20" rx="2" fill="none" stroke="{CYAN}"/>' + t(w - 28 - 60, 42, "CONTRIBUTOR", 10.5, CYAN, MONO, 700, 1.2, "middle")
    mx, my, mw, mh = 28, 64, w - 56, 200
    b += f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" fill="{INK}" stroke="{LINE}"/>'
    g = "".join(f"M{mx} {y}H{mx+mw}" for y in range(my + 40, my + mh, 40))
    b += f'<path d="{g}" stroke="{GRID}"/>'
    rnd = random.Random(8)
    n = 70
    base = my + 118
    pts, anom = [], []
    for i in range(n):
        x = mx + 10 + i * (mw - 20) / (n - 1)
        y = base - 26 * math.sin(i / n * 2 * math.pi * 3) - rnd.uniform(-7, 7)
        if i in (17, 41, 58):
            y += -48 if i != 41 else 52
            anom.append((x, y))
        pts.append((x, y))
    band_top = "M" + " L".join(f"{x:.1f},{base - 26*math.sin(i/n*2*math.pi*3) - 16:.1f}" for i, (x, _) in enumerate(pts))
    band_bot = " L".join(f"{x:.1f},{base - 26*math.sin(i/n*2*math.pi*3) + 16:.1f}" for i, (x, _) in reversed(list(enumerate(pts))))
    b += f'<path d="{band_top} L{band_bot} Z" fill="{BLUE}" opacity=".12"/>'
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    b += f'<path d="{d}" fill="none" stroke="{TXT}" stroke-width="1.3" opacity=".85"/>'
    for k, (x, y) in enumerate(anom):
        b += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{CYAN}"/>'
              f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="none" stroke="{CYAN}"><animate attributeName="r" values="5;16" dur="1.8s" begin="{k*0.6}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="1;0" dur="1.8s" begin="{k*0.6}s" repeatCount="indefinite"/></circle>')
    ax, ay = anom[0]
    cc, cw = chip(ax - 10, my + 12, "ANOMALÍA · P 92", 9.5, CYAN)
    b += cc + f'<path d="M{ax:.1f},{my+32} V{ay-8:.1f}" stroke="{CYAN}"/>'
    # barrido
    b += (f'<rect x="{mx}" y="{my}" width="2" height="{mh}" fill="{CYAN}" opacity=".5">'
          f'<animate attributeName="x" values="{mx};{mx+mw-2}" dur="5s" repeatCount="indefinite"/></rect>')
    b += t(mx + mw - 8, my + 18, "VENTAS DIARIAS · CANAL", 8.5, DIM, MONO, 400, 1, "end")
    b += mini_pipeline(w, 312, [("DETECTA", mx + 18), ("PRIORIZA", w / 2), ("EXPLICA", w - 46)])
    b += t(28, 372, "RADAR DE ANOMALÍAS", 26, TXT, SANS, 800, 1)
    b += t(28, 402, "EN VENTAS", 26, TXT, SANS, 800, 1)
    b += t(28, 436, "XGBOOST · DATABRICKS · GENAI", 10, MUT, MONO, 400, 1.2)
    b += f'<rect x="{w-28-104}" y="420" width="104" height="26" rx="3" fill="none" stroke="{CYAN}"/>' + t(w - 28 - 52, 437, "VER REPO ↗", 10, CYAN, MONO, 700, 1.2, "middle")
    return svg(w, h, b)


# ─────────────────────── REGISTRO DE MISIONES ───────────────────────
def project_row(i, st, name, desc, tech, yr, linked, first=False, last=False):
    h = 66
    live = st == "EN CURSO"
    r = 6
    # fondo de tarjeta: esquinas redondeadas solo arriba (primera fila) y abajo (última)
    top = f"M0.5,{r+0.5} A{r},{r} 0 0 1 {r+0.5},0.5 H{W-r-0.5} A{r},{r} 0 0 1 {W-0.5},{r+0.5}" if first else f"M0.5,0 H{W-0.5}"
    bot = f"V{h-r-0.5} A{r},{r} 0 0 1 {W-r-0.5},{h-0.5} H{r+0.5} A{r},{r} 0 0 1 0.5,{h-r-0.5}" if last else f"V{h} H0.5"
    b = f'<path d="{top} {bot} Z" fill="{PANEL}"/>'
    side = f'M0.5,{h if not last else h-r} V{r if first else 0} M{W-0.5},{r if first else 0} V{h if not last else h-r}'
    b += f'<path d="{side}" stroke="{LINE}" fill="none"/>'
    if first:
        b += f'<path d="{top}" stroke="{LINE}" fill="none"/>'
    if last:
        b += f'<path d="M{W-0.5},{h-r-0.5} A{r},{r} 0 0 1 {W-r-0.5},{h-0.5} H{r+0.5} A{r},{r} 0 0 1 0.5,{h-r-0.5}" stroke="{LINE}" fill="none"/>'
    else:
        b += f'<line x1="20" y1="{h-0.5}" x2="{W-20}" y2="{h-0.5}" stroke="{LINE}"/>'
    b += f'<rect x="1" y="14" width="3" height="{h-28}" fill="{"url(#g)" if live else BLUE}"/>'
    b += t(22, 38, f"P-{i+1:02d}", 10, BLUE, MONO, 700, 1)
    b += t(76, 30, name, 16, TXT, SANS, 600, 0)
    b += t(76, 49, desc, 11.5, MUT, SANS, 400, 0)
    b += t(W - 236, 38, tech, 8.5, DIM, MONO, 400, 1, "end")
    b += (f'<rect x="{W-214}" y="30" width="8" height="8" fill="{BLUE if live else CYAN}">'
          + ('<animate attributeName="opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/>' if live else '') + '</rect>')
    b += t(W - 200, 38, st, 9, TXT, MONO, 700, 1.2)
    if linked:
        b += f'<rect x="{W-70}" y="21" width="56" height="24" rx="3" fill="none" stroke="{LINE}"/>'
        b += t(W - 42, 37, "VER ↗", 9.5, CYAN, MONO, 700, 1, "middle")
    else:
        b += t(W - 42, 37, yr, 9.5, DIM, MONO, 400, 1, "middle")
    return svg(W, h, b)


# ─────────────────────────── STACK ───────────────────────────
def stack():
    rh = 58
    h = 74 + rh * len(STACK) + 20
    b = f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="6" fill="{PANEL}" stroke="{LINE}"/>' + brackets(10, 10, W - 20, h - 20)
    b += f'<rect x="1" y="1" width="{W-2}" height="{h-2}" rx="6" fill="url(#dots)" opacity=".5"/>'
    total = sum(len(v) for _, v in STACK)
    b += t(30, 42, "PAYLOAD · HERRAMIENTAS A BORDO", 9, DIM, MONO, 400, 1.5)
    b += t(W - 30, 42, f"{total} SEÑALES · {len(STACK)} SISTEMAS", 9, DIM, MONO, 400, 1.5, "end")
    for i, (cat, items) in enumerate(STACK):
        y = 62 + i * rh
        b += f'<line x1="28" y1="{y}" x2="{W-28}" y2="{y}" stroke="{GRID}"/>'
        b += t(30, y + 34, f"{i+1:02d}", 10, BLUE, MONO, 700, 1)
        b += t(58, y + 34, cat, 11, TXT, MONO, 700, 2)
        # nivel de señal del sistema
        for k in range(4):
            on = k < min(4, 1 + len(items) // 2)
            b += f'<rect x="{150+k*6}" y="{y+34-4-k*3}" width="3" height="{4+k*3}" fill="{CYAN if on else LINE}"/>'
        x = 192
        for it in items:
            pw = len(it) * 7.4 + 26
            if x + pw > W - 28:
                break
            b += f'<rect x="{x}" y="{y+16}" width="{pw:.0f}" height="26" rx="3" fill="{INK}" stroke="{LINE}"/>'
            b += f'<rect x="{x+9}" y="{y+26}" width="5" height="5" fill="{BLUE}"/>'
            b += t(x + 20, y + 33, it, 12, TXT, SANS, 500, 0)
            x += pw + 8
    return svg(W, h, b)


# ─────────────────────────── FOOTER ───────────────────────────
def footer():
    h = 120
    b = f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="6" fill="{PANEL}" stroke="{LINE}"/>'
    b += f'<rect x="24" y="20" width="{W-48}" height="{h-40}" rx="4" fill="{INK}" stroke="{LINE}"/>'
    c, cw = chip(40, 34, "LOS", 10)
    b += c + t(40 + cw + 10, 47, "LOSS OF SIGNAL · FIN DE PASO", 9, DIM, MONO, 400, 1.5)
    b += t(W - 40, 47, "GUILLEECA · 2026", 9, DIM, MONO, 400, 1.5, "end")
    rnd = random.Random(5)
    for i in range(70):
        x = 40 + i * 6
        fade = max(0.08, 1 - i / 70)
        hh = (4 + rnd.random() * 26) * fade + 2
        b += (f'<rect x="{x}" y="{80-hh/2:.1f}" width="2.5" height="{hh:.1f}" fill="{MUT}" opacity="{0.3+fade*0.7:.2f}">'
              f'<animate attributeName="opacity" values="{0.3+fade*0.7:.2f};{0.15*fade:.2f};{0.3+fade*0.7:.2f}" dur="{1.5+rnd.random()*2:.2f}s" repeatCount="indefinite"/></rect>')
    b += t(W - 40, 80, "FIN DE LA TRANSMISIÓN", 16, TXT, SANS, 800, 2.5, "end")
    b += t(W - 40, 100, "Gracias por pasarte por la estación.", 12, MUT, SANS, 400, 0, "end", 'font-style="italic"')
    return svg(W, h, b)


def main():
    os.makedirs(OUT, exist_ok=True)
    save("header", header())
    for i, (f, canal, tit, acc) in enumerate(LINKS):
        save(f, link_btn(canal, tit, acc, i + 2))
    for f, n, tit in SECCIONES:
        save(f, section(n, tit))
    for i in range(1, 4):
        save(f"divider-{i}", divider(i))
    save("about", about())
    save("work-tfg", work_tfg())
    save("work-vigia", work_vigia())
    save("work-flight", work_flight())
    save("work-pix2pix", work_pix2pix())
    for i, (st, name, desc, tech, yr) in enumerate(PROYECTOS):
        save("row-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"), project_row(i, st, name, desc, tech, yr, linked=st != "EN CURSO", first=i == 0, last=i == len(PROYECTOS) - 1))
    save("stack", stack())
    print("SVG generados en", OUT)


if __name__ == "__main__":
    main()
