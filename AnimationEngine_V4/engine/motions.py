"""Shared motion curves. X lateral, Y up, Z front, rotations in degrees.
Both characters use this exact file. Individual bind positions are in profiles.
"""
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from math import sin, cos, pi

CLIPS = {
    'CombatIdle': (5., True),
    'Attack': (.85, False),
    'Run': (.40, True),
    'Casting': (3., True),
    'Idle': (5., True),
    'Walk': (1.15, True),
    'Block': (.65, False),
    'HitLight': (.55, False),
    'CriticalIdle': (3., True),
    'Jump': (.9, False),
    'Death': (1.35, False),
    'Dead': (1., True),
    'Dodge': (.65, False),
}


def smooth(x):
    x = float(np.clip(x, 0, 1))
    return x * x * (3 - 2 * x)


def ease_curve(t, mode='smooth'):
    t = float(np.clip(t, 0, 1))
    if mode == 'linear':
        return t
    if mode == 'ease_in':      # Explosivo no final (corte da espada)
        return t * t * t
    if mode == 'ease_out':     # Rápido no início, freia suave (impacto -> follow-through)
        return 1.0 - (1.0 - t) ** 3
    if mode == 'snap':
        return t * t * (2.0 * t - 1.0) if t > 0.5 else 0.5 * (2.0 * t) ** 3 * 0.5
    return t * t * (3 - 2 * t)


def mix(a, b, t, mode='smooth'):
    t = ease_curve(t, mode)
    return {
        k: (1 - t) * np.asarray(a.get(k, (0, 0, 0)), dtype=float)
           + t * np.asarray(b.get(k, (0, 0, 0)), dtype=float)
        for k in a.keys() | b.keys()
    }


def keys(k, u, modes=None):
    for idx, ((t, a), (q, b)) in enumerate(zip(k, k[1:])):
        if u <= q + 1e-8:
            m = modes[idx] if modes and idx < len(modes) else 'smooth'
            return mix(a, b, (u - t) / max(q - t, 1e-8), mode=m)
    return k[-1][1]


def envelope(u, points, modes=None):
    return float(keys([(t, {'v': (v, 0, 0)}) for t, v in points], u, modes=modes)['v'][0])


def lag_u(u, delay, clamp_end=True):
    """Cria atraso de fase hierárquico mantendo início (0) e fim (1) travados."""
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    w = sin(pi * u)
    shifted = u - delay * w
    return float(np.clip(shifted, 0.0, 1.0)) if clamp_end else shifted


# Guarda assimétrica mais viva e pronta para combate
GUARD = {
    'Pelvis': (0, -3, 0),
    'Spine': (5, 2, 0),
    'Chest': (4, 2, 0),
    'Head': (-9, -1, 0),
    'UpperArm.L': (-28, 4, 12),
    'UpperArm.R': (-22, -6, -12),
    'Forearm.L': (-82, 0, -10),
    'Forearm.R': (-72, 0, 12),
    'Hand.L': (6, 0, 0),
    'Hand.R': (8, -5, -4),
}


def _motion_v3(name, u):
    u = float(u)
    w = 2 * pi * u
    rot = {**GUARD}
    pelvis = np.array([0., -.021, 0.])
    breath = 0.
    blink = 0.
    hair = 0.
    cloth = 0.

    if name == 'CombatIdle':
        breath = .5 + .5 * sin(2 * w)
        blink = max(0., 1 - abs(u - .6) / .022)
        hair = .45 * sin(w)
        cloth = .35 * sin(w - .5)
        pelvis[0] = .003 * sin(w)
        rot['Chest'] = (4 + 1.1 * sin(2 * w), 2, .5 * sin(w))
        rot['Head'] = (-9 + .7 * sin(w), -1 + 1.5 * sin(w), 0)
    elif name == 'Attack':
        rot = {**GUARD}
        pelvis[2] = .018 * sin(pi * u)
        hair = .6 * sin(w)
        cloth = .7 * sin(w)
        breath = .5 * sin(pi * u)
    elif name in ('Run', 'Walk'):
        s = sin(w)
        c = cos(w)
        rot = {
            'Spine': (8, 4 * s, 0),
            'Chest': (5, -5 * s, 2 * c),
            'Head': (-9, 2 * s, 0),
            'UpperArm.L': (-8 + 37 * s, 0, 3),
            'UpperArm.R': (-8 - 37 * s, 0, -3),
            'Forearm.L': (-65 - 10 * s, 0, 0),
            'Forearm.R': (-65 + 10 * s, 0, 0),
            'Hand.L': (0, 0, 0),
            'Hand.R': (0, 0, 0),
        }
        pelvis[1] = -.012 + .007 * cos(2 * w)
        hair = .7 * sin(w - .4)
        cloth = .8 * sin(w - .7)
        breath = .4 + .35 * cos(2 * w)
        if name == 'Walk':
            rot = {
                'Spine': (2, 2 * s, 0),
                'Chest': (1, -3 * s, 1 * c),
                'Head': (-3, 1 * s, 0),
                'UpperArm.L': (18 * s, 0, 2),
                'UpperArm.R': (-18 * s, 0, -2),
                'Forearm.L': (-20 - 6 * s, 0, 0),
                'Forearm.R': (-20 + 6 * s, 0, 0),
            }
            pelvis[1] = -.009 + .004 * cos(2 * w)
            hair *= .45
            cloth *= .5
    elif name == 'Casting':
        amp = sin(pi * u) ** 2
        theta = 2 * w
        rot = {
            **GUARD,
            'Spine': (3, 3 * sin(w) * amp, 0),
            'Chest': (2, 5 * sin(w) * amp, 0),
            'Head': (-3, 3 * sin(w) * amp, 0),
        }
        for side, sign in [('L', 1), ('R', -1)]:
            rot['UpperArm.' + side] = (
                -24 + amp * (-36 - 21 * sin(theta + sign * .55)),
                0,
                sign * (10 - amp * (21 + 19 * cos(theta + sign * .55))),
            )
            rot['Forearm.' + side] = (-76 + amp * (26 + 25 * cos(theta + sign * .55)), 0, -sign * 9)
            rot['Hand.' + side] = (amp * 12 * sin(theta), 0, sign * amp * 12 * cos(theta))
        blink = max(0., 1 - abs(u - .60) / .035)
        hair = .5 * sin(w)
        cloth = .45 * sin(w)
        breath = .5 + .4 * sin(w)
    elif name == 'Idle':
        rot = {
            'Pelvis': (0, 0, 0),
            'Spine': (0, 0, 0),
            'Chest': (1 * sin(2 * w), 0, .4 * sin(w)),
            'Head': (0, 1 * sin(w), 0),
            'UpperArm.L': (0, 0, 3),
            'UpperArm.R': (0, 0, -3),
            'Forearm.L': (-8, 0, 0),
            'Forearm.R': (-8, 0, 0),
            'Hand.L': (0, 0, 0),
            'Hand.R': (0, 0, 0),
        }
        pelvis[1] = -.003
        breath = .5 + .5 * sin(2 * w)
        blink = max(0, 1 - abs(u - .6) / .023)
        hair = .35 * sin(w)
        cloth = .25 * sin(w)
    elif name == 'Block':
        pose = {
            **GUARD,
            'Spine': (12, 4, 0),
            'Chest': (7, 4, 0),
            'Head': (-14, -4, 0),
            'UpperArm.L': (-56, 5, 6),
            'UpperArm.R': (-54, -8, -8),
            'Forearm.L': (-96, 0, -20),
            'Forearm.R': (-94, 0, 22),
            'Hand.R': (14, -10, -8),
        }
        rot = keys([(0, GUARD), (.20, pose), (.64, pose), (1, GUARD)], u, modes=['ease_out', 'linear', 'smooth'])
        pelvis[1] -= .016 * sin(pi * u)
        cloth = .45 * sin(w)
    elif name == 'HitLight':
        pose = {
            **GUARD,
            'Spine': (-15, 11, -3),
            'Chest': (-11, 6, -2),
            'Head': (8, -9, 4),
            'UpperArm.L': (-8, 0, -12),
            'UpperArm.R': (-6, 0, 14),
            'Forearm.L': (-38, 0, 0),
            'Forearm.R': (-35, 0, 0),
        }
        rot = keys([(0, GUARD), (.18, pose), (.42, pose), (1, GUARD)], u, modes=['ease_out', 'linear', 'smooth'])
        pelvis[2] = -.028 * sin(pi * u)
        blink = max(0, 1 - abs(u - .22) / .18)
        hair = .85 * sin(w)
        cloth = .65 * sin(w)
    elif name == 'CriticalIdle':
        rot = {
            **GUARD,
            'Spine': (17 + 1.5 * sin(w), 0, 3),
            'Chest': (9, 0, 0),
            'Head': (-8, 0, -3),
            'UpperArm.L': (-12, 0, 4),
            'Forearm.L': (-30, 0, 0),
            'UpperArm.R': (-27, 0, -15),
            'Forearm.R': (-105, 0, 28),
        }
        pelvis[1] = -.055 + .003 * sin(w)
        breath = .5 + .5 * sin(2 * w)
        blink = max(0, 1 - abs(u - .6) / .04)
        hair = .25 * sin(w)
        cloth = .25 * sin(w)
    elif name == 'Jump':
        crouch = {
            **GUARD,
            'Spine': (16, 0, 0),
            'Chest': (9, 0, 0),
            'Head': (-16, 0, 0),
            'UpperArm.L': (22, 0, 0),
            'UpperArm.R': (22, 0, 0),
            'Forearm.L': (-25, 0, 0),
            'Forearm.R': (-25, 0, 0),
        }
        air = {
            **GUARD,
            'Spine': (3, 0, 0),
            'Chest': (0, 0, 0),
            'Head': (0, 0, 0),
            'UpperArm.L': (-52, 0, 12),
            'UpperArm.R': (-52, 0, -12),
            'Forearm.L': (-40, 0, 0),
            'Forearm.R': (-40, 0, 0),
        }
        rot = keys([(0, GUARD), (.18, crouch), (.35, air), (.65, air), (.82, crouch), (1, GUARD)], u)
        pelvis[1] = -.019 - .055 * max(0, 1 - abs(u - .18) / .18) - .045 * max(0, 1 - abs(u - .82) / .18)
        hair = .7 * sin(w)
        cloth = .7 * sin(w)
        if .22 < u < .78:
            pelvis[1] += .18 * sin(pi * (u - .22) / .56)
    elif name == 'Dodge':
        evade = {
            **GUARD,
            'Spine': (14, -4, -19),
            'Chest': (6, 8, -14),
            'Head': (-12, -8, 15),
            'UpperArm.L': (-34, 0, 4),
            'UpperArm.R': (-10, 0, -22),
            'Forearm.L': (-88, 0, -8),
            'Forearm.R': (-54, 0, 12),
        }
        rot = keys([(0, GUARD), (.20, evade), (.46, evade), (1, GUARD)], u, modes=['ease_out', 'linear', 'smooth'])
        a = keys([(0, {'a': (0, 0, 0)}), (.20, {'a': (1, 1, 1)}), (.46, {'a': (1, 1, 1)}), (1, {'a': (0, 0, 0)})], u)['a'][0]
        pelvis += np.array([.025 * a, -.024 * a, -.015 * a])
        hair = .55 * sin(w)
        cloth = .6 * sin(w)
        breath = .35 * a
    elif name in ('Death', 'Dead'):
        t = 1. if name == 'Dead' else u
        stumble = {
            **GUARD,
            'Spine': (-9, 0, -5),
            'Chest': (-5, 0, 0),
            'Head': (5, 0, 0),
            'UpperArm.L': (-5, 0, -15),
            'UpperArm.R': (-5, 0, 15),
            'Forearm.L': (-20, 0, 0),
            'Forearm.R': (-20, 0, 0),
        }
        fallen = {
            'Pelvis': (-90, 0, 0),
            'Spine': (0, 0, 0),
            'Chest': (0, 0, 0),
            'Head': (5, 0, -7),
            'UpperArm.L': (-8, 0, -20),
            'UpperArm.R': (-8, 0, 20),
            'Forearm.L': (-15, 0, 0),
            'Forearm.R': (-15, 0, 0),
            'Thigh.L': (5, 0, 0),
            'Thigh.R': (7, 0, 0),
            'Shin.L': (-10, 0, 0),
            'Shin.R': (-10, 0, 0),
        }
        rot = keys([(0, GUARD), (.25, stumble), (.85, fallen), (1, fallen)], t)
        q = np.clip((t - .25) / .6, 0, 1)
        q = q * q * (3 - 2 * q)
        pelvis[1] = -.019 - .055 * sin(pi * min(t / .25, 1)) - .255 * q
        pelvis[2] = -.09 * q
        blink = min(1., max(0., (t - .30) / .25))
        hair = .4 * sin(pi * t)
        cloth = .3 * sin(pi * t)
    else:
        raise ValueError(name)

    return rot, pelvis, np.array([breath, blink, hair, cloth], np.float32)


def _eval_attack_layered(u):
    """Avalia o Attack com atraso hierárquico (Pelve -> Tronco -> Braço -> Punho)
    e curvas de aceleração assimétricas para golpe de espada com peso e chicote.
    """
    modes = ['smooth', 'ease_in', 'ease_out', 'smooth']

    # 1. Pelve & Centro de Gravidade (lidera o movimento)
    u_pelvis = lag_u(u, -0.025)
    pelvis_keys = [
        (0.00, {'Pelvis': GUARD['Pelvis']}),
        (0.22, {'Pelvis': (-4, -18, 4)}),
        (0.42, {'Pelvis': (10, 20, -5)}),
        (0.58, {'Pelvis': (7, 15, -3)}),
        (1.00, {'Pelvis': GUARD['Pelvis']}),
    ]

    # 2. Coluna e Peito (respondem logo após o quadril)
    u_torso = lag_u(u, 0.015)
    torso_keys = [
        (0.00, {'Spine': GUARD['Spine'], 'Chest': GUARD['Chest']}),
        (0.22, {'Spine': (-7, -15, 3), 'Chest': (-8, -14, 3)}),
        (0.42, {'Spine': (18, 16, -4), 'Chest': (14, 15, -3)}),
        (0.58, {'Spine': (14, 11, -2), 'Chest': (10, 10, -2)}),
        (1.00, {'Spine': GUARD['Spine'], 'Chest': GUARD['Chest']}),
    ]

    # 3. Cabeça (mantém foco no alvo com contrarrotação e absorção)
    u_head = lag_u(u, 0.030)
    head_keys = [
        (0.00, {'Head': GUARD['Head']}),
        (0.22, {'Head': (10, 26, -3)}),
        (0.42, {'Head': (-24, -28, 4)}),
        (0.58, {'Head': (-20, -20, 3)}),
        (1.00, {'Head': GUARD['Head']}),
    ]

    # 4. Braço da Espada (UpperArm.R) e Braço de Equilíbrio (UpperArm.L)
    u_arm = lag_u(u, 0.045)
    arm_keys = [
        (0.00, {
            'UpperArm.R': GUARD['UpperArm.R'],
            'UpperArm.L': GUARD['UpperArm.L'],
            'Forearm.L': GUARD['Forearm.L'],
        }),
        (0.22, {
            'UpperArm.R': (-132, -16, -14),
            'UpperArm.L': (-38, 10, 18),
            'Forearm.L': (-92, 0, -14),
        }),
        (0.42, {
            'UpperArm.R': (-16, 12, -18),
            'UpperArm.L': (-10, -14, 22),
            'Forearm.L': (-65, 0, -8),
        }),
        (0.58, {
            'UpperArm.R': (-8, 16, -14),
            'UpperArm.L': (-14, -10, 18),
            'Forearm.L': (-70, 0, -9),
        }),
        (1.00, {
            'UpperArm.R': GUARD['UpperArm.R'],
            'UpperArm.L': GUARD['UpperArm.L'],
            'Forearm.L': GUARD['Forearm.L'],
        }),
    ]

    # 5. Antebraço e Punho da Espada (chicoteiam por último: +0.070 de atraso)
    u_wrist = lag_u(u, 0.070)
    wrist_keys = [
        (0.00, {'Forearm.R': GUARD['Forearm.R'], 'Hand.R': GUARD['Hand.R'], 'Hand.L': GUARD['Hand.L']}),
        (0.22, {'Forearm.R': (-68, 0, 8), 'Hand.R': (-28, -12, 10), 'Hand.L': (10, 0, 0)}),
        (0.42, {'Forearm.R': (-16, 0, 4), 'Hand.R': (26, 14, -12), 'Hand.L': (2, 0, 0)}),
        (0.58, {'Forearm.R': (-12, 0, 2), 'Hand.R': (34, 18, -15), 'Hand.L': (4, 0, 0)}),
        (1.00, {'Forearm.R': GUARD['Forearm.R'], 'Hand.R': GUARD['Hand.R'], 'Hand.L': GUARD['Hand.L']}),
    ]

    rot = {}
    rot.update(keys(pelvis_keys, u_pelvis, modes=modes))
    rot.update(keys(torso_keys, u_torso, modes=modes))
    rot.update(keys(head_keys, u_head, modes=modes))
    rot.update(keys(arm_keys, u_arm, modes=modes))
    rot.update(keys(wrist_keys, u_wrist, modes=modes))

    dx = 0.014 * envelope(u, [(0, 0), (.22, -1.0), (.42, 1.1), (.62, 0.9), (1, 0)], modes=modes)
    dy = -0.023 - 0.032 * envelope(u, [(0, 0), (.22, 0.45), (.42, 1.15), (.62, 0.85), (1, 0)], modes=modes)
    dz = envelope(u, [(0, 0), (.22, -0.022), (.42, 0.056), (.62, 0.048), (1, 0)], modes=modes)

    d = np.array([dx, dy, dz])
    m = np.array([
        0.5 + 0.30 * sin(pi * u),
        0.0,
        0.85 * sin(2 * pi * lag_u(u, 0.06)) * sin(pi * u),
        0.95 * sin(2 * pi * lag_u(u, 0.09)) * sin(pi * u),
    ], np.float32)
    return rot, d, m


# V4.1 full-body choreography; distances in normalized body heights.
def motion(name, u):
    u = float(u)
    w = 2 * pi * u
    s = sin(w)
    c = cos(w)
    rot, d, m = _motion_v3(name, u)
    rot = dict(rot)
    d = d.copy()
    m = m.copy()

    if name in ('Run', 'Walk'):
        run = name == 'Run'
        s_arm = sin(w - 0.18)
        c_arm = cos(w - 0.18)
        c_fore = cos(w - 0.38)
        rot.update({
            'Pelvis': (4 if run else 1, (-7 if run else -4) * c, (3.2 if run else 2.0) * s),
            'Spine': (19 if run else 6, (11 if run else 6) * c, -2.5 * s),
            'Chest': (6 if run else 2, (8 if run else 4) * c, 2.0 * s),
            'Head': (-22 if run else -7, (-11 if run else -5) * c, -1.5 * s),
            'UpperArm.L': (-10 + (44 if run else 24) * c_arm, 0, (11 if run else 6) - 3 * s_arm),
            'UpperArm.R': (-10 - (44 if run else 24) * c_arm, 0, (-11 if run else -6) - 3 * s_arm),
            'Forearm.L': ((-70 if run else -25) + (16 if run else 8) * c_fore, 0, -4),
            'Forearm.R': ((-70 if run else -25) - (16 if run else 8) * c_fore, 0, 4),
            'Hand.L': (5 + 8 * cos(w - 0.55), 0, 0),
            'Hand.R': (5 - 8 * cos(w - 0.55), 0, 0),
        })
        d[:] = [
            (.012 if run else .009) * s,
            (-.029 if run else -.017) + (.013 if run else .006) * cos(2 * w - 0.35),
            .008 if run else 0,
        ]
        m[:] = [
            .48 + .25 * cos(2 * w),
            0,
            .75 * sin(w - .55) if run else .35 * sin(w - .55),
            .85 * sin(w - .85) if run else .38 * sin(w - .85),
        ]

        if run:
            # V4.3: sprint, with 50-degree global chest pitch and stabilized head.
            rot['Pelvis'] = (7, -7*c, 3.2*s)
            rot['Spine'] = (32, 11*c, -2.5*s)
            parent_chest = R.from_euler('xyz', rot['Pelvis'], degrees=True) * R.from_euler('xyz', rot['Spine'], degrees=True)
            desired_chest = R.from_euler('xyz', (50 + 1.5*cos(2*w), 12*c, 2.7*s), degrees=True)
            rot['Chest'] = (parent_chest.inv() * desired_chest).as_euler('xyz', degrees=True)
            parent_rotation = R.identity()
            for bone in ('Pelvis', 'Spine', 'Chest'):
                parent_rotation = parent_rotation * R.from_euler('xyz', rot[bone], degrees=True)
            desired_head = R.from_euler('xyz', (15+1.5*cos(2*w), 2*c, -.7*s), degrees=True)
            rot['Head'] = (parent_rotation.inv() * desired_head).as_euler('xyz', degrees=True)
            d[1] -= .008
            d[2] += .018
            rot['UpperArm.L'] = (-15 + 50*c_arm, 0, 11 - 3*s_arm)
            rot['UpperArm.R'] = (-15 - 50*c_arm, 0, -11 - 3*s_arm)

    elif name == 'Attack':
        return _eval_attack_layered(u)

    elif name == 'CombatIdle':
        b_chest = sin(2 * w)
        b_arm = sin(2 * w - 0.45)
        b_fore = sin(2 * w - 0.85)
        rot.update({
            'Pelvis': (0, -3 + 2.4 * s, 1.6 * s),
            'Spine': (5 + 1.5 * b_chest, 2 - 1.2 * s, -1.1 * s),
            'Chest': (4 + 2.0 * b_chest, 2 - 1.2 * s, .6 * s),
            'Head': (-9 - 1.4 * b_chest, -1 + 1.8 * s, -.4 * s),
            'UpperArm.L': (-28 + 2.4 * s + 1.2 * b_arm, 4, 12 + .8 * b_arm),
            'UpperArm.R': (-22 - 2.4 * s + 1.2 * b_arm, -6, -12 - .8 * b_arm),
            'Forearm.L': (-82 + 3.0 * b_fore, 0, -10),
            'Forearm.R': (-72 - 3.0 * b_fore, 0, 12),
            'Hand.L': (6 + 1.8 * sin(2 * w - 1.1), 0, 0),
            'Hand.R': (8 - 1.8 * sin(2 * w - 1.1), -5, -4),
        })
        d[:] = [.007 * s, -.023 + .004 * b_chest, .004 * s]

    elif name == 'Casting':
        a = sin(pi * u) ** 2
        rot['Pelvis'] = (2 * a, -5 * s * a, 2.5 * cos(w) * a)
        rot['Spine'] = (5 + 5 * sin(2 * w) * a, 6 * s * a, -2.5 * cos(w) * a)
        rot['Chest'] = (4 + 4 * cos(2 * w) * a, 8 * s * a, 2.5 * s * a)
        rot['Head'] = (-9 + 9 * a - 4 * sin(2 * w) * a, -6 * s * a, -2 * s * a)
        d[:] = [.012 * s * a, -.024 - .017 * a * (.55 + .45 * cos(2 * w)), .013 * a * sin(w)]
        m[0] = .5 + .35 * sin(w)

    elif name == 'Idle':
        b_chest = sin(2 * w)
        b_arm = sin(2 * w - 0.5)
        rot.update({
            'Pelvis': (0, 1.5 * s, 1.1 * s),
            'Spine': (1.4 * b_chest, -1.2 * s, -.9 * s),
            'Chest': (1.6 * b_chest, -.8 * s, .5 * s),
            'Head': (-1.1 * b_chest, 1.8 * s, -.3 * s),
            'UpperArm.L': (2.0 * s + .8 * b_arm, 0, 3.5),
            'UpperArm.R': (-2.0 * s + .8 * b_arm, 0, -3.5),
            'Forearm.L': (-9 - 2.4 * sin(2 * w - 0.9), 0, 0),
            'Forearm.R': (-9 + 2.4 * sin(2 * w - 0.9), 0, 0),
        })
        d[:] = [.005 * s, -.008 + .003 * b_chest, 0]

    elif name in ('Block', 'HitLight', 'Dodge', 'Jump'):
        a = envelope(u, [(0, 0), (.21, 1), (.46, 1), (1, 0)], modes=['ease_out', 'linear', 'smooth'])
        if name == 'Block':
            rot['Pelvis'] = (5 * a, -5 * a, 2 * a)
            d[2] = -.016 * a
            d[1] = -.023 - .032 * a
            rot['Head'] = (-9 - 6 * a, 0, 0)
            m[0] = .5 + .2 * a
        elif name == 'HitLight':
            rot['Pelvis'] = (-8 * a, 8 * a, -5 * a)
            d[:] = [-.011 * a, -.023 - .022 * a, -.042 * a]
            rot['Head'] = (-9 + 14 * a, -9 * a, 6 * a)
            m[0] = .5 - .3 * a
        elif name == 'Dodge':
            rot['Pelvis'] = (5 * a, -9 * a, -8 * a)
            d[:] = [.042 * a, -.023 - .030 * a, -.018 * a]
            m[0] = .5 + .2 * a
        else:
            cr = envelope(u, [(0, 0), (.18, 1), (.33, 0), (.67, 0), (.82, 1), (1, 0)])
            air = sin(pi * np.clip((u - .22) / .56, 0, 1))
            rot['Pelvis'] = (6 * cr - 4 * air, 0, 0)
            d[1] += -.005 * cr - .004 * (1 - a)
            rot['Head'] = (-9 - 5 * cr + 7 * air, 0, 0)
            m[0] = .5 + .25 * air

    elif name == 'CriticalIdle':
        rot['Pelvis'] = (6 + 1.5 * s, 3, 3)
        rot['Spine'] = (17 + 2.5 * sin(2 * w), 0, 3)
        rot['Chest'] = (10 + 2 * sin(2 * w), -4, 0)
        rot['Head'] = (-8 + 3 * s, 2 * s, -3)
        rot['UpperArm.L'] = (-12 + 4 * s, 0, 6)
        rot['Forearm.R'] = (-105 + 4 * sin(2 * w), 0, 28)
        d[:] = [.006 * s - .008, -.059 + .004 * sin(2 * w), .012 + .004 * s]

    elif name == 'Death':
        a = envelope(u, [(0, 0), (.14, 1), (.25, 0), (1, 0)])
        rot['Pelvis'] = (-4 * a, 7 * a, -7 * a) if u <= .25 else rot.get('Pelvis', (0, 0, 0))
        d[0] = -.012 * a
        d[1] -= .004 * (1 - smooth(u / .25))

    return rot, d, m


def foot_target(name, u, side, p):
    sign = 1 if side == 'L' else -1
    target = p.copy()
    if name in ('Run', 'Walk'):
        ph = (u + (0 if side == 'L' else .5)) % 1.
        run = name == 'Run'
        stride = .125 if run else .082
        if ph < .5:
            target[2] += stride * (1 - 4 * ph)
        else:
            t = (ph - .5) * 2
            target[2] += stride * (-1 + 2 * smooth(t))
            target[1] += (.098 if run else .040) * sin(pi * t)
        target[0] += sign * (.005 if run else .003)
    elif name != 'Idle':
        target[0] += sign * .018
        target[2] += (.014 if side == 'L' else -.014)
        if name == 'Attack' and side == 'L':
            target[2] += .092 * envelope(u, [(0, 0), (.12, 0), (.35, 1), (.64, 1), (.90, 0), (1, 0)])
            target[1] += .030 * envelope(u, [(0, 0), (.12, 0), (.23, 1), (.35, 0), (.64, 0), (.77, 1), (.90, 0), (1, 0)])
        elif name == 'Dodge' and side == 'L':
            target[0] += .060 * envelope(u, [(0, 0), (.23, 1), (.52, 1), (1, 0)])
            target[1] += .020 * envelope(u, [(0, 0), (.12, 1), (.23, 0), (.52, 0), (.76, 1), (1, 0)])
        elif name == 'HitLight' and side == 'R':
            target[2] -= .038 * envelope(u, [(0, 0), (.18, 1), (.46, 1), (1, 0)])
            target[1] += .014 * envelope(u, [(0, 0), (.10, 1), (.23, 0), (.52, 0), (.74, 1), (1, 0)])
        elif name == 'Jump' and .22 < u < .78:
            a = sin(pi * (u - .22) / .56)
            target[1] += .215 * a
            target[2] += (.025 if side == 'L' else -.025) * a
    return target


def align(a, b):
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    v = np.cross(a, b)
    s = np.linalg.norm(v)
    c = np.clip(a @ b, -1, 1)
    if s < 1e-8:
        if c > 0:
            return np.eye(3)
        axis = np.cross(a, [1, 0, 0] if abs(a[0]) < .8 else [0, 1, 0])
        return R.from_rotvec(axis / np.linalg.norm(axis) * pi).as_matrix()
    return R.from_rotvec(v / s * np.arctan2(s, c)).as_matrix()


def evaluate(profile, name, u):
    names = profile['names']
    parent = profile['parents']
    p = np.array(profile['joints'])
    rot, delta, morph = motion(name, u)
    locals = np.zeros((len(p), 4, 4))
    G = np.zeros_like(locals)
    for i, n in enumerate(names):
        locals[i] = np.eye(4)
        locals[i, :3, 3] = p[i] - (p[parent[i]] if parent[i] >= 0 else 0)
        locals[i, :3, :3] = R.from_euler('xyz', rot.get(n, (0, 0, 0)), degrees=True).as_matrix()
        if n == 'Pelvis':
            locals[i, :3, 3] += delta
        G[i] = (G[parent[i]] @ locals[i]) if parent[i] >= 0 else locals[i]
    if name == 'Dead' or (name == 'Death' and u > .25):
        if name == 'Death' and u < .85:
            last = evaluate(profile, 'Death', .25)[0]
            blend = np.clip((u - .25) / .6, 0, 1)
            blend = blend * blend * (3 - 2 * blend)
            for n in ('Thigh.L', 'Shin.L', 'Foot.L', 'Thigh.R', 'Shin.R', 'Foot.R'):
                i = names.index(n)
                locals[i, :3, :3] = Slerp(
                    [0, 1], R.from_matrix(np.stack([last[i, :3, :3], locals[i, :3, :3]]))
                )([blend]).as_matrix()[0]
                G[i] = G[parent[i]] @ locals[i]
        return locals, G, morph
    # analytic 2-bone IK: knee bends toward front; planted ankle targets
    for side, sign in [('L', 1), ('R', -1)]:
        a, b, c = [names.index(n + '.' + side) for n in ('Thigh', 'Shin', 'Foot')]
        root = G[parent[a]]
        hip = G[a, :3, 3]
        target = p[c].copy()
        target = foot_target(name, u, side, target)
        L1 = np.linalg.norm(p[b] - p[a])
        L2 = np.linalg.norm(p[c] - p[b])
        v = target - hip
        dist = np.clip(np.linalg.norm(v), abs(L1 - L2) + 1e-5, L1 + L2 - 1e-5)
        v = v / np.linalg.norm(v)
        target = hip + v * dist
        pole = np.array([0., 0., 1.])
        pole -= v * (pole @ v)
        pole /= max(np.linalg.norm(pole), 1e-6)
        along = (L1 * L1 + dist * dist - L2 * L2) / (2 * dist)
        knee = hip + v * along + pole * np.sqrt(max(0, L1 * L1 - along * along))
        A = align(p[b] - p[a], knee - hip)
        B = align(p[c] - p[b], target - knee)
        locals[a, :3, :3] = root[:3, :3].T @ A
        locals[b, :3, :3] = A.T @ B
        locals[c, :3, :3] = B.T
        for i in (a, b, c):
            G[i] = G[parent[i]] @ locals[i]
    return locals, G, morph
