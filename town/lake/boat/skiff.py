"""How the aluminium boat moves: the core, one line here for one line in csharp/Skiff.cs. Pure Python, no libraries.
Axes of the boat and of the world: x right / east, y forward / north, z up; z = 0 is the lake at rest. Metres, kilograms, seconds, radians. See README.md."""
import json, math, os
T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'table.json'))); RHO, G = 1000., 9.81
sat = lambda v: 0. if v < 0 else 1. if v > 1 else v
clamp = lambda v, a, b: a if v < a else b if v > b else v
def rot(q):
    w, x, y, z = q; return (1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y))
class Waves:
    """Four trains of small waves for a wind over so many metres of open water (JONSWAP's growth curves for a short fetch)."""
    def __init__(s, wind=0., to=0., fetch=600.):
        """wind m/s; to: compass way it blows toward, degrees."""
        s.w = []; s.hs = 0.; s.tp = 1.
        if wind < .3: return
        f = G * fetch / wind ** 2; s.hs = min(.0016 * math.sqrt(f), .24) * wind ** 2 / G; s.tp = min(.286 * f ** (1 / 3), 8.1) * wind / G
        for k, (share, stretch, turn, ph) in enumerate(((.50, 1., 0., .3), (.28, .74, 24., 2.1), (.14, 1.32, -17., 4.4), (.08, .55, -38., 1.2))):
            om = 2 * math.pi / (s.tp * stretch); kk = om * om / G; a = math.radians(to + turn); s.w.append((s.hs / math.sqrt(8) * math.sqrt(share), kk * math.sin(a), kk * math.cos(a), om, ph))
    def height(s, x, y, t):
        h = 0.
        for a, kx, ky, om, ph in s.w: h += a * math.sin(kx * x + ky * y - om * t + ph)
        return h
    def all(s, x, y, t):
        """Height, slope east, slope north, speed upward."""
        h = sx = sy = u = 0.
        for a, kx, ky, om, ph in s.w: f = kx * x + ky * y - om * t + ph; c = a * math.cos(f); h += a * math.sin(f); sx += kx * c; sy += ky * c; u -= om * c
        return h, sx, sy, u
class Input:
    def __init__(s): s.throttle = 0.; s.gear = 0; s.steer = 0.; s.tilt = 0.; s.running = True; s.oar_l = s.oar_r = 0.; s.paddle = 0.; s.paddle_side = 1; s.bail = 0.; s.push = (0., 0., 0.); s.wind = (0., 0.)
class Line:
    """A rope from a place on the boat to a fixed place: pulls when longer than length."""
    def __init__(s, at, to, length, k=2600., c=160.): s.at, s.to, s.length, s.k, s.c = at, to, length, k, c; s.pull = 0.
class Dock:
    """Middle line from a to b, width, height of the deck over the lake."""
    def __init__(s, ax, ay, bx, by, width, deck): L = math.hypot(bx - ax, by - ay); s.x, s.y, s.ux, s.uy, s.h, s.w, s.deck = (ax + bx) / 2, (ay + by) / 2, (bx - ax) / L, (by - ay) / L, L / 2, width / 2, deck
class Person:
    def __init__(s, kg, at, up=.18): s.kg = kg; s.at = list(at); s.to = tuple(at); s.up = up; s.aboard = True     # up: how high the weight works over seat or floor. Less than the middle of the body (.27, .95), because people keep themselves upright over their seat or feet
class Skiff:
    STEP = .005
    def __init__(s, x=0., y=0., heading=0.):
        a = -math.radians(heading) / 2; s.p = [x, y, -.07]; s.q = [math.cos(a), 0., 0., math.sin(a)]; s.v = [0., 0., 0.]; s.w = [0., 0., 0.]; s.t = 0.; s.people = []; s.lines = []; s.docks = []; s.waves = Waves(); s.ground = None
        s.water = 0.; s.inner = -9.; s.rpm = 0.; s.stroke = 0.; s.over = False; s.aground = 0.; s.skeg_hit = False; s.thrust = 0.; s.wet = 0.; s.blade = (0., 0.); s.mass = 0.
    def add(s, kg, role):
        at = next(tuple(k[1:]) for k in T['seats'] + T['stand'] if k[0] == role); p = Person(kg, at, .35 if role == 'paddler' else .18); s.people.append(p); return p
    # ---- one frame
    def step(s, dt, c):
        n = max(1, math.ceil(dt / s.STEP - 1e-6)); h = dt / n
        for _ in range(n): s._sub(h, c)
    def _sub(s, dt, c):
        T_ = T; R = rot(s.q); r0, r1, r2, r3, r4, r5, r6, r7, r8 = R; px, py, pz = s.p; vx, vy, vz = s.v; wx, wy, wz = s.w; wv = s.waves
        # masses: hull, motor, can, oars, people
        m = mx = my = mz = 0.
        for k in T_['mass']: m += k[0]; mx += k[0] * k[1]; my += k[0] * k[2]; mz += k[0] * k[3]
        for q in s.people:
            if not q.aboard: continue
            for i in range(3): d = q.to[i] - q.at[i]; q.at[i] += clamp(d, -.8 * dt, .8 * dt)
            m += q.kg; mx += q.kg * q.at[0]; my += q.kg * q.at[1]; mz += q.kg * (q.at[2] + q.up)
        gx, gy, gz = mx / m, my / m, mz / m; s.mass = m; hs = T_['hull_spin']; hk = T_['mass'][0][0]; ix, iy, iz = hk * hs[0], hk * hs[1], hk * hs[2]
        for k in T_['mass']: a, b, d = k[1] - gx, k[2] - gy, k[3] - gz; ix += k[0] * (b * b + d * d); iy += k[0] * (a * a + d * d); iz += k[0] * (a * a + b * b)
        for q in s.people:
            if q.aboard: a, b, d = q.at[0] - gx, q.at[1] - gy, q.at[2] + q.up - gz; ix += q.kg * (b * b + d * d + .8 * .8 / 12); iy += q.kg * (a * a + d * d + .8 * .8 / 12); iz += q.kg * (a * a + b * b)
        cx, cy, cz = r0 * gx + r1 * gy + r2 * gz, r3 * gx + r4 * gy + r5 * gz, r6 * gx + r7 * gy + r8 * gz; F = [0., 0., -m * G]; M = [0., 0., 0.]           # force, and moment about the middle of mass, both in the world
        def push(fx, fy, fz, rx, ry, rz): F[0] += fx; F[1] += fy; F[2] += fz; rx -= cx; ry -= cy; rz -= cz; M[0] += ry * fz - rz * fy; M[1] += rz * fx - rx * fz; M[2] += rx * fy - ry * fx
        ahead = vx * r1 + vy * r4 + vz * r7; speed = math.sqrt(vx * vx + vy * vy + vz * vz); g_ = sat((speed - T_['v_plane'][0]) / (T_['v_plane'][1] - T_['v_plane'][0])); c1 = T_['c_low'] + (T_['c_plane'] - T_['c_low']) * g_ * g_ * (3 - 2 * g_)
        # water inside: how high it stands
        if r8 < .2: s.inner = 9.                                                                                    # on its side or over: open to the lake
        elif s.water > 1e-4:
            z = max(s.inner, -2.) if s.inner < 5 else pz + .3
            for _ in range(5):
                V = A = 0.
                for q in T_['points']:
                    d = z - (pz + r6 * q[0] + r7 * q[1] + r8 * q[2])
                    if d > 0: a = -q[3] * (r6 * q[4] + r7 * q[5] + r8 * q[6]); V += a * d; A += a
                z += clamp((s.water - V) / max(A, .6), -.15, .15)
            s.inner = z
        else: s.inner = -9.
        # the skin: pressure at rest, pressure of the stream, friction
        wet = 0.; area = 0.; free = r8 < .2
        for q in T_['points']:
            x, y, z, A = q[0], q[1], q[2], q[3]; rx, ry, rz = r0 * x + r1 * y + r2 * z, r3 * x + r4 * y + r5 * z, r6 * x + r7 * y + r8 * z; h, hx, hy, hu = wv.all(px + rx, py + ry, s.t); d = h - pz - rz; area += A; nx, ny, nz = r0 * q[4] + r1 * q[5] + r2 * q[6], r3 * q[4] + r4 * q[5] + r5 * q[6], r6 * q[4] + r7 * q[5] + r8 * q[6]; P = 0.; k = q[7] * math.sqrt(max(0., 1 - nz * nz)) + 1e-4; d = d if d > k else (d + k) * (d + k) / (4 * k) if d > -k else 0.            # a patch goes under bit by bit
            if d > 0:
                e = sat(d / .05); wet += A * e; ux, uy, uz = vx + wy * rz - wz * ry, vy + wz * rx - wx * rz, vz + wx * ry - wy * rx - hu; u = math.sqrt(ux * ux + uy * uy + uz * uz); un = ux * nx + uy * ny + uz * nz
                P = e * .5 * RHO * (c1 * u * un + T_['c_damp'] * (un - vx * nx - vy * ny))
                P = max(P, -RHO * G * d)
                if not free: k = -RHO * G * d * A * nz; push(-k * hx, -k * hy, k, rx, ry, rz)           # at rest: upward only, the rest cancels round a closed hull; on a slope it pushes downhill
                k = .5 * RHO * T_['cf'] * u * A * e; push(-k * (ux - un * nx), -k * (uy - un * ny), -k * (uz - un * nz), rx, ry, rz)
            if not free and s.inner > pz + rz: push(0., 0., RHO * G * (s.inner - pz - rz) * A * nz, rx, ry, rz)
            if P: P *= A; push(-P * nx, -P * ny, -P * nz, rx, ry, rz)
        s.wet = wet / area; W = sat(s.wet / .35)
        for v, x, y, z in T_['foam']:                                                                               # displaces the water that came in
            rx, ry, rz = r0 * x + r1 * y + r2 * z, r3 * x + r4 * y + r5 * z, r6 * x + r7 * y + r8 * z; lev = wv.height(px + rx, py + ry, s.t) if free else s.inner; f = sat((lev - pz - rz + .12) / .24); push(0., 0., f * (v + (.008 if free else .004)) * RHO * G, rx, ry, rz)
        for q in s.people:                                                                                          # a body in the water carries nearly itself
            if not q.aboard or (s.inner < -1 and not free): continue
            x, y, z = q.at; rx, ry, rz = r0 * x + r1 * y + r2 * z, r3 * x + r4 * y + r5 * z, r6 * x + r7 * y + r8 * z; f = sat(((wv.height(px + rx, py + ry, s.t) if free else s.inner) - pz - rz) / .5)
            if f > 0: push(0., 0., f * .95 * q.kg * G, rx, ry, rz)
        if speed > .3 and W > 0: k = T_['hump_bow'] * m * G * W * math.exp(-((speed - T_['v_hump']) / T_['w_hump']) ** 2) * sat(ahead / speed); M[0] += k * r0; M[1] += k * r3; M[2] += k * r6   # it climbs its own bow wave
        if speed > .3 and W > 0: k = -T_['hump'] * m * G * W * math.exp(-((speed - T_['v_hump']) / T_['w_hump']) ** 2) / speed; push(k * vx, k * vy, 0., cx, cy, cz)
        if free and s.wet > 0: k = -(60. + 180. * speed); push(k * vx, k * vy, k * vz, cx, cy, cz)                       # bottom up, full of water: slow
        for x, y, z in T_['keel']:                                                                                  # keel strip against going sideways
            rx, ry, rz = r0 * x + r1 * y + r2 * z, r3 * x + r4 * y + r5 * z, r6 * x + r7 * y + r8 * z
            if wv.height(px + rx, py + ry, s.t) < pz + rz: continue
            ux, uy, uz = vx + wy * rz - wz * ry, vy + wz * rx - wx * rz, vz + wx * ry - wy * rx; side = ux * r0 + uy * r3 + uz * r6; k = -.5 * RHO * T_['keel_area'] * (T_['keel_lift'] * abs(ahead) + T_['keel_drag'] * abs(side)) * side; push(k * r0, k * r3, k * r6, rx, ry, rz)
        # water over the edge, out of it, and bailing
        if r8 >= .2:
            E = T_['rim']; flow = 0.; hw = []; hz = []
            for x, y, z in E: rx, ry, rz = r0 * x + r1 * y + r2 * z, r3 * x + r4 * y + r5 * z, r6 * x + r7 * y + r8 * z; hw.append(wv.height(px + rx, py + ry, s.t)); hz.append(pz + rz)
            for i in range(len(E)):
                a = E[i]; b = E[(i + 1) % len(E)]; L = math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2); z = (hz[i] + hz[(i + 1) % len(E)]) / 2; o = (hw[i] + hw[(i + 1) % len(E)]) / 2; hi, lo = (o, s.inner) if o > s.inner else (s.inner, o); d = hi - z
                if d > 0: flow += (1 if o > s.inner else -1) * L * 1.7 * d * math.sqrt(d) * sat((hi - max(lo, z)) / d * 3)
            s.water = max(0., s.water + dt * (flow - c.bail / RHO)); s.over = False
        else:
            s.over = True; s.water = 1.2
            for q in s.people: q.aboard = False                                                                     # everyone in the lake
        s.water = min(s.water, 1.2)
        # outboard
        tilt = math.radians(clamp(c.tilt, 0., 68.)); st = math.radians(clamp(c.steer, -45., 45.)); a, b = T_['pivot'], T_['prop']; dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; x, y, z = a[0] - dy * math.sin(st), a[1] + dy * math.cos(st), b[2]; tp = T_['tilt_pivot']; ct, sn = math.cos(-tilt), math.sin(-tilt); y0, z0 = y - tp[1], z - tp[2]; y, z = tp[1] + y0 * ct - z0 * sn, tp[2] + y0 * sn + z0 * ct
        rx, ry, rz = r0 * x + r1 * y + r2 * z, r3 * x + r4 * y + r5 * z, r6 * x + r7 * y + r8 * z; deep = wv.height(px + rx, py + ry, s.t) - pz - rz; e = sat((deep + .02) / .14); ux, uy, uz = vx + wy * rz - wz * ry, vy + wz * rx - wx * rz, vz + wx * ry - wy * rx
        tx, ty = -math.sin(st), math.cos(st); fx, fy, fz = r0 * tx + r1 * ty, r3 * tx + r4 * ty, r6 * tx + r7 * ty; sx, sy, sz = r0 * ty - r1 * tx, r3 * ty - r4 * tx, r6 * ty - r7 * tx; s.thrust = 0.
        if c.running and not s.over:
            if s.rpm < 300: s.rpm = T_['idle']
            K = T_['torque']; k = 0
            while k < len(K) - 2 and s.rpm > K[k + 1][0]: k += 1
            full = max(0., K[k][1] + (K[k + 1][1] - K[k][1]) * (s.rpm - K[k][0]) / (K[k + 1][0] - K[k][0])); th = sat(c.throttle) if c.gear > 0 else sat(c.throttle) * .6 if c.gear < 0 else sat(c.throttle) * .35; Q = full * th - (1 - th) * 1.6 * s.rpm / 3000 + 7. * sat((T_['idle'] + 150 - s.rpm) / 300)
            n = s.rpm / 60 / T_['gear']; D = T_['prop_d']; I = T_['inertia']; slope = 0.
            if c.gear and e > 0:
                va = (ux * fx + uy * fy + uz * fz) * (1 if c.gear > 0 else -1); J = va / (max(n, 1.) * D); kt = clamp(T_['kt0'] * (1 - J / T_['j0']), -.25, .5); kq = clamp(T_['kq0'] * (1 - J / T_['jq']), .004, .07); load = RHO * kq * n * n * D ** 5 * e / (T_['gear'] * T_['gear_eff']); Q -= load; slope = 2 * load / max(s.rpm * math.pi / 30, 30.)
                s.thrust = RHO * kt * n * n * D ** 4 * e * (1. if c.gear > 0 else -.62) * (1 if tilt < .5 else 0)
            s.rpm = clamp(s.rpm + dt * Q / (I + dt * slope) * 30 / math.pi, 0., 6400.)
        else: s.rpm = max(0., s.rpm - 4000 * dt)
        if s.thrust: push(s.thrust * fx, s.thrust * fy, s.thrust * fz, rx, ry, rz)
        if e > 0: us = ux * sx + uy * sy + uz * sz; uf = ux * fx + uy * fy + uz * fz; k = -.5 * RHO * T_['skeg'] * e * T_['skeg_lift'] * math.sqrt(us * us + uf * uf) * us; j = -.5 * RHO * T_['leg_drag'] * e * abs(uf) * uf; push(k * sx + j * fx, k * sy + j * fy, k * sz + j * fz, rx, ry, rz)
        # oars and paddle
        big = max(abs(c.oar_l), abs(c.oar_r)); bl = [0., 0.]
        if big > .02 or abs(c.paddle) > .02:
            rate = T_['oar_rate'][0] + T_['oar_rate'][1] * big if big > .02 else T_['paddle_rate'][0] + T_['paddle_rate'][1] * abs(c.paddle); s.stroke = (s.stroke + rate * dt) % 1.; f = s.stroke / T_['oar_drive']; pull = math.sin(math.pi * f) if f < 1 else 0.
            for i, eff in ((0, c.oar_l), (1, c.oar_r)):
                if abs(eff) < .02 or pull <= 0 or big <= .02: continue
                x, y, z = T_['oar'][1 - i]; rx, ry, rz = r0 * x + r1 * y + r2 * z, r3 * x + r4 * y + r5 * z, r6 * x + r7 * y + r8 * z; go = (vx + wy * rz - wz * ry) * r1 + (vy + wz * rx - wx * rz) * r4; sl = T_['oar_v'] * pull * abs(eff) - go * (1 if eff > 0 else -1)
                if sl > 0: k = min(.5 * RHO * T_['oar_cd'] * T_['oar_area'] * sl * sl, T_['oar_f'] * abs(eff) * 1.35) * (1 if eff > 0 else -1); push(k * r1, k * r4, 0., rx, ry, rz); bl[i] = k
            if big <= .02 and pull > 0:
                x, y, z = .82 * c.paddle_side, .1, .2; rx, ry, rz = r0 * x + r1 * y + r2 * z, r3 * x + r4 * y + r5 * z, r6 * x + r7 * y + r8 * z; go = vx * r1 + vy * r4; sl = T_['paddle_v'] * pull * abs(c.paddle) - go * (1 if c.paddle > 0 else -1)
                if sl > 0: k = min(.5 * RHO * 1.3 * T_['paddle_area'] * sl * sl, T_['paddle_f'] * abs(c.paddle) * 1.35) * (1 if c.paddle > 0 else -1); push(k * r1, k * r4, 0., rx, ry, rz); bl[0 if c.paddle_side < 0 else 1] = k
        s.blade = (bl[0], bl[1])
        # wind on what stands out of the water
        ax, ay = c.wind[0] - vx, c.wind[1] - vy; a = ax * r0 + ay * r3; b = ax * r1 + ay * r4; k = .5 * 1.2 * T_['wind_cd'] * math.sqrt(ax * ax + ay * ay) * (1 - .7 * sat(s.water / .8)); fa, fb = k * T_['wind_side'] * a, k * T_['wind_front'] * b; push(fa * r0 + fb * r1, fa * r3 + fb * r4, 0., r2 * .45 + r1 * .15, r5 * .45 + r4 * .15, r8 * .45 + r7 * .15)
        F[0] += c.push[0]; F[1] += c.push[1]; F[2] += c.push[2]
        # bottom and beach
        s.aground = 0.; s.skeg_hit = False
        if s.ground:
            for i in range(len(T_['contact']) + 1):
                if i < len(T_['contact']): x, y, z = T_['contact'][i]
                else:
                    if tilt > .7: continue
                    x, y, z = 0., -2.45, -.27
                rx, ry, rz = r0 * x + r1 * y + r2 * z, r3 * x + r4 * y + r5 * z, r6 * x + r7 * y + r8 * z; X, Y = px + rx, py + ry; d = s.ground(X, Y) - pz - rz
                if d <= 0: continue
                nx, ny = s.ground(X - .3, Y) - s.ground(X + .3, Y), s.ground(X, Y - .3) - s.ground(X, Y + .3); L = math.sqrt(nx * nx + ny * ny + .36); nx, ny, nz = nx / L, ny / L, .6 / L; ux, uy, uz = vx + wy * rz - wz * ry, vy + wz * rx - wx * rz, vz + wx * ry - wy * rx; un = ux * nx + uy * ny + uz * nz; k = max(0., (22000. if i < 8 else 5000.) * d * nz - 900. * un); ux -= un * nx; uy -= un * ny; uz -= un * nz; u = math.sqrt(ux * ux + uy * uy + uz * uz); j = -.45 * k / max(u, 2.25 * k * dt / m, 1e-3); push(k * nx + j * ux, k * ny + j * uy, k * nz + j * uz, rx, ry, rz); s.aground += k
                if i == 8: s.skeg_hit = True
        # docks: the gunwale rubs along the edge
        for D_ in s.docks:
            if abs(px - D_.x) + abs(py - D_.y) > D_.h + 5: continue
            for x, y, z in T_['rim']:
                rx, ry, rz = r0 * x + r1 * y + r2 * z, r3 * x + r4 * y + r5 * z, r6 * x + r7 * y + r8 * z
                if pz + rz < D_.deck - .35 or pz + rz > D_.deck + .75: continue
                X, Y = px + rx - D_.x, py + ry - D_.y; a = X * D_.ux + Y * D_.uy; b = -X * D_.uy + Y * D_.ux; da, db = D_.h - abs(a), D_.w - abs(b)
                if da <= 0 or db <= 0: continue
                if db < da: k = 1 if b > 0 else -1; nx, ny, d = -D_.uy * k, D_.ux * k, db
                else: k = 1 if a > 0 else -1; nx, ny, d = D_.ux * k, D_.uy * k, da
                ux, uy = vx + wy * rz - wz * ry, vy + wz * rx - wx * rz; un = ux * nx + uy * ny; k = max(0., 9000. * d - 700. * un); ux -= un * nx; uy -= un * ny; u = math.sqrt(ux * ux + uy * uy); j = -.25 * k / max(u, .1); push(k * nx + j * ux, k * ny + j * uy, 0., rx, ry, rz)
        for l in s.lines:
            x, y, z = l.at; rx, ry, rz = r0 * x + r1 * y + r2 * z, r3 * x + r4 * y + r5 * z, r6 * x + r7 * y + r8 * z; dx, dy, dz = l.to[0] - px - rx, l.to[1] - py - ry, l.to[2] - pz - rz; L = math.sqrt(dx * dx + dy * dy + dz * dz); l.pull = 0.
            if L > l.length: dx /= L; dy /= L; dz /= L; un = (vx + wy * rz - wz * ry) * dx + (vy + wz * rx - wx * rz) * dy + (vz + wx * ry - wy * rx) * dz; l.pull = max(0., l.k * (L - l.length) - l.c * un); push(l.pull * dx, l.pull * dy, l.pull * dz, rx, ry, rz)
        # the push of all this: water carried along makes the boat heavier, differently each way
        ad, asp = T_['added'], T_['added_spin']; fl = RHO * min(s.water, .9); m0, m1, m2 = m * (1 + ad[0] * W) + fl, m * (1 + ad[1] * W) + fl * .6, m * (1 + ad[2] * W) + fl; ix, iy, iz = ix * (1 + asp[0] * W) + fl * 1.0, iy * (1 + asp[1] * W) + fl * .12, iz * (1 + asp[2] * W) + fl * 1.0
        a, b, d = (F[0] * r0 + F[1] * r3 + F[2] * r6) / m0, (F[0] * r1 + F[1] * r4 + F[2] * r7) / m1, (F[0] * r2 + F[1] * r5 + F[2] * r8) / m2; ax, ay, az = r0 * a + r1 * b + r2 * d, r3 * a + r4 * b + r5 * d, r6 * a + r7 * b + r8 * d
        a, b, d = (M[0] * r0 + M[1] * r3 + M[2] * r6) / ix, (M[0] * r1 + M[1] * r4 + M[2] * r7) / iy, (M[0] * r2 + M[1] * r5 + M[2] * r8) / iz; bx, by, bz = r0 * a + r1 * b + r2 * d, r3 * a + r4 * b + r5 * d, r6 * a + r7 * b + r8 * d
        ux, uy, uz = vx + wy * cz - wz * cy + ax * dt, vy + wz * cx - wx * cz + ay * dt, vz + wx * cy - wy * cx + az * dt; wx += bx * dt; wy += by * dt; wz += bz * dt; k = 1 - dt * .05; wx *= k; wy *= k; wz *= k                    # speed of the middle of mass, then back to the boat's own zero
        s.w = [wx, wy, wz]; s.v = [ux - (wy * cz - wz * cy), uy - (wz * cx - wx * cz), uz - (wx * cy - wy * cx)]
        s.p = [px + s.v[0] * dt, py + s.v[1] * dt, pz + s.v[2] * dt]; w, x, y, z = s.q; k = dt / 2; w, x, y, z = w + k * (-wx * x - wy * y - wz * z), x + k * (wx * w + wy * z - wz * y), y + k * (wy * w + wz * x - wx * z), z + k * (wz * w + wx * y - wy * x); L = math.sqrt(w * w + x * x + y * y + z * z); s.q = [w / L, x / L, y / L, z / L]; s.t += dt
    # ---- what the game shows
    def right(s):
        """People in the water have turned it back: upright, full to the edge."""
        h = s.heading(); a = -math.radians(h) / 2; s.q = [math.cos(a), 0., 0., math.sin(a)]; s.w = [0., 0., 0.]; s.v = [0., 0., 0.]; s.p[2] = -.35; s.water = .75; s.inner = 0.; s.over = False
    def heading(s): R = rot(s.q); return math.degrees(math.atan2(R[1], R[4])) % 360
    def trim(s): return math.degrees(math.asin(clamp(rot(s.q)[7], -1, 1)))                                     # bow up
    def heel(s): R = rot(s.q); return math.degrees(math.atan2(-R[6], R[8]))                                      # right side down
    def speed(s): R = rot(s.q); return s.v[0] * R[1] + s.v[1] * R[4] + s.v[2] * R[7]
