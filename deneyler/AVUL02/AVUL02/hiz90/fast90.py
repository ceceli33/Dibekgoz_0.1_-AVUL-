"""T80 controller, exact Python fast path for finite float inputs in AVUL.

Supply the unchanged t80/loop80.py beside the hiz90 directory.  AVUL keeps
all six states as Python floats.  The order of products and builtin sum()
are intentional.  No array reduction, fast-math or reassociation is used.
"""
from hashlib import sha256
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location
from math import exp

_SOURCE = Path(__file__).resolve().parents[1] / "t80" / "loop80.py"
if sha256(_SOURCE.read_bytes()).hexdigest() != "5ccc23848311bc448b7f95eb6de25b2b716b3b890a824facf7855b2bf83c8ef5":
    raise ImportError("Bu hızlandırıcı yalnız doğrulanmış T80 sürümüne uygundur.")
_spec = spec_from_file_location("_avul_loop_reference", _SOURCE)
_ref = module_from_spec(_spec)
_spec.loader.exec_module(_ref)
LABELS, RATE, W, BASE = _ref.LABELS, _ref.RATE, _ref.W, _ref.BASE
init = _ref.init


def clip(x):
    # Keep the same closed interval and signed zero tie as max(0.,min(1.,x)).
    return 0. if x <= 0. else (x if x < 1. else 1.)


def drive(s, water, gap, stale, age):
    slow = s['slow']
    trend = clip(.5 + 3 * (slow - s['fast']))
    return [1 - water / 8, stale, .5 * age + .5 * trend, clip(2 * gap + .4 * trend),
            clip(.5 + 1.8 * (.25 - slow) + .5 * gap), float(s['last'])]


def step(x, u, linked=True):
    x0, x1, x2, x3, x4, x5 = x
    h0, h1, h2, h3, h4, h5 = u
    if linked:
        a, b, c, d, e, f = x0-.5, x1-.5, x2-.5, x3-.5, x4-.5, x5-.5
        # Nonzero products in W row order. Finite inputs make all skipped
        # products +/-0. Any zero target is mapped to +0. by clip().
        h0 += sum((.06*c, .15*f))
        h1 += sum((-.13*a, -.15*d, .23*e, -.12*f))
        h2 += sum((-.20*a, .35*b, -.05*d, -.10*e, -.19*f))
        h3 += sum((.31*a, -.17*b, -.13*c, .18*e, .08*f))
        h4 += sum((-.11*c, .11*d, -.07*f))
        h5 += sum((.08*a, .16*c, -.06*d))
    # Keep the subtractions.  1. - .18 and .82 need not round identically.
    return [(1.-.30)*x0 + .30*clip(h0), (1.-.18)*x1 + .18*clip(h1),
            (1.-.22)*x2 + .22*clip(h2), (1.-.25)*x3 + .25*clip(h3),
            (1.-.11)*x4 + .11*clip(h4), (1.-.085)*x5 + .085*clip(h5)]


def choose(s, u, gap, age, mode):
    a, b, c, d, e, f = s['x'] = step(s['x'], u, mode != 'independent')
    features = [1., a-.5, b-.5, c-.5, d-.5, e-.5, f-.5]
    g0, g1, g2, g3, g4, g5, g6 = s['b']
    val = sum((g0*1., g1*features[1], g2*features[2], g3*features[3],
               g4*features[4], g5*features[5], g6*features[6]))
    logit = val - 11*gap + .75*(age-.5)
    return 1/(1+exp(-logit)), features


def learn(s, features, p, flip, y, pred, mode):
    if mode != 'frozen':
        scale = .055*(y-s['reward'])*(int(flip)-p)
        weights = []
        for anchor, b, f in zip(BASE, s['b'], features):
            v = .9995*(b-anchor) + scale*f
            weights.append(anchor + (-1.5 if v < -1.5 else (v if v < 1.5 else 1.5)))
        s['b'] = weights
    err = (y-pred)**2
    s['fast'] += .15*(err-s['fast'])
    s['slow'] += .022*(err-s['slow'])
    s['reward'] += .055*(y-s['reward'])
    s['last'] = int(flip)
