#!/usr/bin/env python3
"""ZK-SMC02 recase: exploded turntable reel (9:16) and assembly stills (4:5), rendered from FreeCAD.

Run with FreeCAD open (zk_smc02_recase loaded, freecad-mcp RPC on 127.0.0.1:9875):
    python3 tools/render_story.py reel   render/zk-smc02_exploded_reel.mp4 [work_dir]
    python3 tools/render_story.py stills render/ [work_dir]
    python3 tools/render_story.py parts  render/parts/ [work_dir]
Copies every visible part (world shape, document colour) into a temporary "Render" document, so the model is
never moved; frames go to work_dir (default: system temp), composited on white, ffmpeg H.264.
Explodes along the assembly axis Z (front of the device up); the scene turns about Z.
"""
import os, sys, json, glob, time, subprocess, tempfile, xmlrpc.client
from PIL import Image, ImageDraw, ImageFilter

MODE = sys.argv[1] if len(sys.argv) > 1 else 'reel'
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.abspath('render/zk-smc02_exploded_reel.mp4')
HERE = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else os.path.join(tempfile.gettempdir(), 'zk_story')
RAW, COMP, TEST = [os.path.join(HERE, d) for d in ('raw', 'comp', 'test')]
DOC = 'zk_smc02_recase'
SS, FPS = 1.5, 30
PARTS = ['Enclosure', 'Frame', 'ClampStrip']


def rpc():
    return xmlrpc.client.ServerProxy('http://127.0.0.1:9875', allow_none=True)


def run(code):
    r = rpc().execute_code(code)
    if not r.get('success'):
        raise RuntimeError(str(r)[:2000])
    return r.get('message', '')


def wait_free(max_s=600):
    t0 = time.time()
    while time.time() - t0 < max_s:
        try:
            if rpc().execute_code("print('ok')").get('success'):
                return True
        except Exception:
            pass
        time.sleep(3)
    return False


SETUP = r'''
import FreeCAD as App, FreeCADGui as Gui, Part, math
V = App.Vector
src = App.getDocument(%(doc)r)
# explode offsets, world mm (front of the device = +Z)
def offset(o, sh):
    n = o.Name; lab = o.Label; cx = sh.BoundBox.Center.x
    par = [p.Name for p in o.InListRecursive]
    if n == 'Knob': return V(0, 0, 105)
    if n == 'Enclosure': return V(0, 0, 70)
    if n == 'ClampStrip': return V(20, 0, 70)
    if n == 'ClampStrip_L': return V(-20, 0, 70)
    bb = sh.BoundBox; cy = bb.Center.y
    if 'Clamp_Fasteners' in par:  # clamp strip screws out sideways, nuts into the cavity
        if lab.startswith('M2-Nut'): return V(-9 if cx > 0 else 9, 0, 70)
        return V(36 if cx > 0 else -36, 0, 70)
    if lab.startswith('M2x5-Screw') and bb.ZLength < max(bb.XLength, bb.YLength):  # radial frame screws, with the walls
        if bb.YLength > bb.XLength: return V(0, 14 if cy > 0 else -14, 70)
        return V(14 if cx > 0 else -14, 0, 70)
    if lab.startswith('M3x8-Screw'): return V(0, 0, 14)  # controller board screws, out of the board front
    if lab.startswith('M2x5-Screw'): return V(0, 0, -10)  # protoboard screws, above the lifted TMC board
    if n == 'Overlay': return V(0, 0, 40)
    if n in ('Button_CW', 'Button_CCW', 'Button_RunStop'): return V(0, 0, 22)
    if n == 'Frame': return V(0, 0, -45)
    if n == 'TMC2209_Heatsink': return V(0, 0, -46)
    if n == 'TMC2209_Thermal_Pad': return V(0, 0, -33)
    if 'TMC_Board' in par: return V(0, 0, -22)
    return V()
def chain(o):
    pl = App.Placement()
    p = [x for x in o.InList if x.TypeId == 'App::Part']
    while p:
        pl = p[0].Placement.multiply(pl)
        p = [x for x in p[0].InList if x.TypeId == 'App::Part']
    return pl
def colour(o):
    lo = o.getLinkedObject(True) if o.TypeId == 'App::Link' else o
    for vo in (lo.ViewObject, o.ViewObject):
        try:
            return tuple(vo.ShapeAppearance[0].DiffuseColor[:3])
        except Exception:
            pass
    return (0.25, 0.25, 0.27)
parts = []
for o in src.Objects:
    if o.TypeId not in ('PartDesign::Body', 'App::Link', 'Part::Feature', 'Part::Box', 'Part::FeaturePython'): continue
    if any(p.TypeId == 'PartDesign::Body' for p in o.InList): continue
    if not o.ViewObject or not o.ViewObject.Visibility: continue
    vis = True
    for p in o.InListRecursive:
        if p.TypeId == 'App::Part' and p.ViewObject and not p.ViewObject.Visibility: vis = False
    if not vis: continue
    try:
        sh = Part.getShape(o) if o.TypeId != 'Part::Box' and o.TypeId != 'Part::Feature' else o.Shape.copy()
    except Exception:
        continue
    if sh.isNull() or not sh.Solids: continue
    sh = sh.transformGeometry(chain(o).toMatrix()) if o.TypeId != 'App::Link' else sh
    col = colour(o)
    if o.TypeId == 'App::Link' and o.getLinkedObject(True).TypeId == 'App::Part': col = (0.22, 0.22, 0.24)
    parts.append((o.Name, sh, col, offset(o, sh)))
if 'Render' in App.listDocuments(): App.closeDocument('Render')
doc = App.newDocument('Render')
recs = []
for n, sh, col, off in parts:
    f = doc.addObject('Part::Feature', 'P_' + n); f.Shape = sh
    recs.append(dict(o=f, base=App.Placement(f.Placement), off=off, col=col))
doc.recompute()
for r in recs:
    vo = r['o'].ViewObject; c = r['col']
    vo.Deviation = 0.05; vo.AngularDeflection = 6
    m = App.Material(); m.DiffuseColor = c; m.AmbientColor = tuple(x * 0.45 for x in c)
    m.SpecularColor = (0.15, 0.15, 0.15); m.EmissiveColor = (0, 0, 0); m.Shininess = 0.2
    vo.ShapeAppearance = [m]
    lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    vo.DisplayMode = 'Flat Lines'; vo.LineWidth = 2.0
    vo.LineColor = (0.5, 0.5, 0.53) if lum < 0.3 else tuple(x * 0.4 for x in c)
omax = max(r['off'].Length for r in recs)
def smooth(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def ease(t, ol, stagger=0.35):
    dly = stagger * (1 - ol / omax) if omax else 0
    return smooth((t - dly) / (1 - stagger))
gd = Gui.getDocument('Render'); v = gd.ActiveView
PV = App.ParamGet('User parameter:BaseApp/Preferences/View')
if not hasattr(App, '_story_prefs'):  # keep the user's values if an earlier run was not cleaned up
    App._story_prefs = (PV.GetBool('EnablePreselection', True), PV.GetBool('EnableSelection', True), PV.GetBool('ShowNaviCube', True))
PV.SetBool('ShowNaviCube', False)
PV.SetBool('EnablePreselection', False); PV.SetBool('EnableSelection', False)
Gui.Selection.clearSelection()
v.setCameraType('Perspective')
def bbox(t):
    b = App.BoundBox()
    for r in recs:
        sh = r['o'].Shape.BoundBox
        s = r['off'] * ease(t, r['off'].Length) if t > 0 else V()
        b.add(App.BoundBox(sh.XMin + s.x, sh.YMin + s.y, sh.ZMin + s.z, sh.XMax + s.x, sh.YMax + s.y, sh.ZMax + s.z))
    return b
def pose(st):
    t = st.get('t', 0.0); C = V(*st['C']); only = st.get('only')
    for r in recs:
        vis = (not only) or r['o'].Name == 'P_' + only
        if r['o'].ViewObject.Visibility != vis: r['o'].ViewObject.Visibility = vis
    R = App.Placement(V(), App.Rotation(V(0, 0, 1), st['theta']), C)
    for r in recs:
        s = r['off'] * ease(t, r['off'].Length) if r['off'].Length > 0 else V()
        r['o'].Placement = R.multiply(App.Placement(s, App.Rotation())).multiply(r['base'])
    el = math.radians(st.get('el', 22)); d = V(0, math.cos(el), -math.sin(el))
    T = V(*st['T']); D = st['D']
    cam = v.getCameraNode()
    v.setViewDirection((d.x, d.y, d.z))
    cam.heightAngle.setValue(0.5)
    p = T - d * D
    cam.position.setValue(p.x, p.y, p.z); cam.focalDistance.setValue(D)
    cam.nearDistance.setValue(D * 0.2); cam.farDistance.setValue(D * 4)
App._story = dict(pose=pose, recs=recs, v=v)
info = {}
for t in (0.0, 1.0):
    b = bbox(t); info['%%g' %% t] = [b.Center.x, b.Center.y, b.Center.z, b.XLength, b.YLength, b.ZLength]
for r in recs:
    b = r['o'].Shape.BoundBox; info[r['o'].Name[2:]] = [b.Center.x, b.Center.y, b.Center.z, b.XLength, b.YLength, b.ZLength]
print('JSON' + __import__('json').dumps(dict(n=len(recs), info=info)))
'''

FRAMES = r'''
import FreeCAD as App, FreeCADGui as Gui, time
S = App._story; t0 = time.time()
for st in %(states)r:
    Gui.Selection.clearSelection()
    S['pose'](st)
    S['v'].saveImage(st['file'], st['w'], st['h'], 'Transparent')
print('ok %%d in %%.1fs' %% (len(%(states)r), time.time() - t0))
'''

CLEANUP = r'''
import FreeCAD as App
PV = App.ParamGet('User parameter:BaseApp/Preferences/View')
if hasattr(App, '_story_prefs'):
    PV.SetBool('EnablePreselection', App._story_prefs[0]); PV.SetBool('EnableSelection', App._story_prefs[1])
    PV.SetBool('ShowNaviCube', App._story_prefs[2])
    del App._story_prefs
if 'Render' in App.listDocuments(): App.closeDocument('Render')
if %(doc)r in App.listDocuments(): App.setActiveDocument(%(doc)r)
print('closed')
'''


def render(states, label):
    i = 0; per = None
    while i < len(states):
        size = 3 if per is None else max(1, int(60 / max(per, 0.05)))
        chunk = states[i:i + size]; t0 = time.time()
        try:
            run(FRAMES % dict(states=chunk))
        except Exception as e:
            if 'STUCK' in str(e) or 'timed out' in str(e) or 'timeout' in str(e).lower():
                wait_free(); per = (per or 1) * 1.5; continue
            raise
        per = (time.time() - t0) / len(chunk); i += len(chunk)
        print(f'  {label} {i}/{len(states)} ({per:.2f}s/frame)', flush=True)


def fill(path):
    a = Image.open(path).getchannel('A'); b = a.getbbox()
    if not b: return 0, 0
    return (b[2] - b[0]) / a.width, (b[3] - b[1]) / a.height


def easeio(u):
    u = min(1, max(0, u)); return u * u * u * (u * (6 * u - 15) + 10)


def calibrate(info, t, thetas, el, w, h, fw_max, fh_max, tag, only=None):
    """camera distance so the subject fills fw_max x fh_max over the given angles"""
    c = info[only] if only else info['%g' % t]; C, L = c[:3], c[3:]
    Ca = C if only else info['0'][:3]
    D = 2.4 * max(L)
    for it in range(4):
        sts = [dict(t=t, C=Ca, T=C, D=D, theta=th, el=el, only=only, file=os.path.join(TEST, f'{tag}_{it}_{th}.png'),
                    w=w // 4, h=h // 4) for th in thetas]
        render(sts, f'cal {tag}')
        fw, fh = max((fill(s['file']) for s in sts), key=lambda x: max(x[0] / fw_max, x[1] / fh_max))
        sc = max(fw / fw_max, fh / fh_max)
        D *= 1 + (sc - 1) * 1.15
        if abs(sc - 1) < 0.03: break
    print('cam', tag, round(D), round(sc, 3), flush=True)
    return C, D


def compose(files, W, H, out_pattern):
    for i, f in enumerate(files):
        fr = Image.open(f).convert('RGBA').resize((W, H), Image.LANCZOS)
        img = Image.new('RGB', (W, H), (255, 255, 255))
        a = fr.getchannel('A'); b = a.getbbox()
        if b:
            x0, _, x1, yb = b; cx = (x0 + x1) / 2; rw = (x1 - x0) * 0.40; rh = max(8, (x1 - x0) * 0.04)
            sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse([cx - rw, yb - rh, cx + rw, yb + rh], fill=60)
            sh = sh.filter(ImageFilter.GaussianBlur(rh))
            img = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), img, sh)
        img.paste(fr, (0, 0), fr)
        img.save(out_pattern % i if '%' in out_pattern else out_pattern)


def main():
    for d in (RAW, COMP, TEST):
        os.makedirs(d, exist_ok=True)
        for f in glob.glob(os.path.join(d, '*.png')): os.remove(f)
    try:  # SETUP turns the selection highlight off; the finally below always restores it
        msg = run(SETUP % dict(doc=DOC))
        js = json.loads(msg[msg.index('JSON') + 4:].strip().splitlines()[0]); info = js['info']
        print('parts', js['n'], flush=True)
        Ca = info['0'][:3]
        if MODE == 'reel':
            W, H = 1080, 1920; EL = 24
            CA, DA = calibrate(info, 0.0, (0, 45, 90, 135), EL, W, H, 0.80, 0.55, 'asm')
            CE, DE = calibrate(info, 1.0, (0, 45, 90, 135), EL, W, H, 0.80, 0.78, 'exp')
            S = []
            n = 75  # assembled, a quarter turn
            for i in range(n):
                S.append(dict(t=0.0, T=CA, D=DA, theta=30 + 90 * i / n))
            for i in range(n):  # explode while turning
                u = easeio(i / (n - 1))
                S.append(dict(t=u, T=[a + (b - a) * u for a, b in zip(CA, CE)], D=DA + (DE - DA) * u, theta=120 + 90 * i / n))
            for i in range(n):  # exploded, turning
                S.append(dict(t=1.0, T=CE, D=DE, theta=210 + 90 * i / n))
            for i in range(n):  # assemble while turning
                u = easeio(i / (n - 1))
                S.append(dict(t=1 - u, T=[b + (a - b) * u for a, b in zip(CA, CE)], D=DE + (DA - DE) * u, theta=300 + 90 * i / n))
            for i, s in enumerate(S):
                s.update(C=Ca, el=EL, file=os.path.join(RAW, 'raw_%04d.png' % i), w=int(W * SS), h=int(H * SS))
            print('frames', len(S), flush=True)
            render(S, 'frames')
        elif MODE == 'parts':
            W, H = 1080, 1350
            shots = []
            S = []
            for name in PARTS:
                C, D = calibrate(info, 0.0, (35,), 28, W, H, 0.70, 0.70, name, only=name)
                shots.append((name,))
                S.append(dict(t=0.0, C=C, T=C, D=D, theta=35, el=28, only=name, w=int(W * SS), h=int(H * SS),
                              file=os.path.join(RAW, f'{name}.png')))
            render(S, 'parts')
        else:
            W, H = 1080, 1350
            shots = [('assembled_front', 0.0, 35, 26), ('exploded', 1.0, 35, 22), ('assembled_rear', 0.0, 215, -28)]
            S = []
            for name, t, th, el in shots:
                C, D = calibrate(info, t, (th,), el, W, H, 0.82, 0.82, name)
                S.append(dict(t=t, C=Ca, T=C, D=D, theta=th, el=el, w=int(W * SS), h=int(H * SS),
                              file=os.path.join(RAW, f'{name}.png')))
            render(S, 'stills')
    finally:
        wait_free(); print(run(CLEANUP % dict(doc=DOC)), flush=True)
    if MODE == 'reel':
        files = sorted(glob.glob(os.path.join(RAW, 'raw_*.png')))
        for f in glob.glob(os.path.join(COMP, '*.png')): os.remove(f)
        compose(files, W, H, os.path.join(COMP, 'frame_%04d.png'))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(COMP, 'frame_%04d.png'),
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT],
                       check=True)
        print('wrote', OUT, len(files), 'frames', flush=True)
    else:
        os.makedirs(OUT, exist_ok=True)
        for name, *_ in shots:
            compose([os.path.join(RAW, f'{name}.png')], W, H, os.path.join(OUT, f'zk-smc02_{name}.png'))
            print('wrote', os.path.join(OUT, f'zk-smc02_{name}.png'), flush=True)


if __name__ == '__main__':
    main()
