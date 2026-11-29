"""Paired A/B of a pilot-policy variant on the same games (same seeds): gain in score (100*kill by T8 + 50*pod win) with a 95% interval.
python3 tools/policy_ab.py <deck> <module> <variant> [games]   variants: keep_all, keep_lands, keep_strict3, cmd_wait_t3, cmd_tax_cap6"""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core, fastrun
W = {'cmd_wait_t3': lambda s, g: g.T >= 3 and getattr(type(s).__mro__[1], 'want_cmd', lambda s2, g2: True)(s, g), 'cmd_tax_cap6': lambda s, g: g.tax < 6}
deck, modn, var = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 2000
m = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
base = [r[0] for r in fastrun.rows(m, D, C, 4242, N)]
cls = type(m.MOD); orig = cls.keep if hasattr(cls, 'keep') else None; ow = cls.want_cmd
V = {'keep_all': lambda s, g, h: True,
     'keep_lands': lambda s, g, h: 2 <= sum(1 for c in h if g.is_land(c)) <= 5,
     'keep_strict3': lambda s, g, h: 3 <= sum(1 for c in h if g.is_land(c)) <= 5 and (orig(s, g, h) if orig else True)}
(setattr(cls, 'want_cmd', W[var]) if var in W else setattr(cls, 'keep', V[var])); os.environ['POLICY_VARIANT'] = var       # a separate cache key (fastrun caches by deck + engine fingerprint)
alt = [r[0] for r in fastrun.rows(m, D, C, 4242, N)]
cls.keep = orig; cls.want_cmd = ow; os.environ.pop('POLICY_VARIANT', None)
print('%-20s %-14s gain vs current keep rule %s' % (deck, var, fastrun.ci([a - b for a, b in zip(alt, base)])))
