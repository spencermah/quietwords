"""Builds levels.json. Usage: python3 -I make_levels.py <wordlist-english dir> <python libs dir> <out>"""
import sys, json, random, re
from collections import Counter
W, LIBS, OUT = sys.argv[1:4]
sys.path.insert(0, LIBS)
from wordfreq import zipf_frequency
random.seed(7)
def load(kinds, tiers):
    s = set()
    for k in kinds:
        for t in tiers:
            s |= {w for w in json.load(open(f'{W}/{k}-words-{t}.json')) if re.fullmatch('[a-z]{3,7}', w)}
    return s
common = load(['english', 'american'], [10, 20, 35])
valid = load(['english', 'american', 'british'], [10, 20, 35, 40, 50, 55, 60, 70])
# Never shown as answers. Rude or grim words, plus names/abbreviations that slip through.
BAD = set('''ass asses arse anal anus tit tits teat teats sex sexes sexy sexist rape raped raper rapes rapist slut sluts whore whores
bitch bastard crap craps piss pissed fuck shit damn damned hell cunt cock cocks dick dicks prick pricks penis vagina semen sperm porn nude nudes
naked boob boobs bra bras fart farts turd poop pee pees peed fag fags dyke gay gays homo nazi nazis negro nigger spic coon coons gook retard
retards rectal rectum erotic orgasm orgy orgies pubic lust lusts bugger bum bums butt butts screw screws tramp hooker pimp pimps
die died dies dying dead death deaths deadly kill kills killed killer murder corpse coffin coffins grave graves tomb tombs suicide cancer cancers
tumor tumors senile dementia stroke strokes slay slain slave slaves slaver enslave gun guns bomb bombs bombed terror hang hanged lynch
drug drugs heroin cocaine opium dope stab stabs stabbed bleed bleeds bled gore gory torture victim victims abuse abused abuses hate hated hates
fat fats fatty ugly idiot moron stupid dumb lame loser slob feces urine urinal vomit vomits pus
sen rev etc org com www app non pro con pros cons ems ens els ref refs rep reps mas pas yep yah hes shes ids lib libs vs mic mics min mins max
gen dis mil hos ads sis tho thru int amp amps ohm ohms erg ergs dos mac mes res ext tel est ago's ell ells ion ions dew
ins roe cad vie cam chi ugh sic feds bop scum filth herpes condom condoms fetus arson evils evil psych famine atheist mans bans wan hitler virgin virgins
breast breasts mistress sexual lesbian lesbians sperms bloody blood demon demons satan hell assault rifle rifles bullet bullets shoot shooter shot shots
stalin racist racism racial muslim muslims jewish islam islamic christ allah penal pedo naughty kinky nipple nipples pussy bisexual hostage hostages
cocky wound wounds wounded fatal lethal dismal invalid insane obese autism autistic hiv aids abort aborted illness disease diseased funeral poison
widow widows orphan orphans beaten beating ransom corpses mortal deceased starve starved lonely burial buried bury execute lesion lesions
colon urinary uterus ovary scrotum negros niggers faggot faggots hookers thug thugs prison meth weed weeds stoned stoner junkie toilet diaper
incest ghetto booty fascist trump thigh thighs trauma hatred sinner tinder god hackers hacker stigma carol maria china sally peter lee ken lolls heath goddam savage savages coward obesity
cue hun err ark sup din ain ids gel dub dun rem'''.split()) - {'min','amp'}
base_ok = lambda w: w in common and w not in BAD
ans = {w for w in common if base_ok(w) and zipf_frequency(w, 'en') >= 3.35}
print(len(common), len(valid), len(ans))
sub = lambda w, c: not (Counter(w) - c)
mask = lambda w: sum(1 << (ord(ch) - 97) for ch in set(w))
validm = [(w, mask(w)) for w in sorted(valid)]
ansm = [(w, mask(w)) for w in sorted(ans)]
times = Counter()  # how often each answer has been used, so the same short words don't keep coming back

def layout(words, need, cols, rows):
    """One random crossword fill. Returns placed list or None."""
    g, dirs, placed = {}, {}, []
    def fits(w, x, y, d):
        dx, dy = (1, 0) if d == 0 else (0, 1)
        if (x-dx, y-dy) in g or (x+dx*len(w), y+dy*len(w)) in g: return -1
        hits = 0
        for i, ch in enumerate(w):
            p = (x+dx*i, y+dy*i)
            if p in g:
                if g[p] != ch or d in dirs[p]: return -1
                hits += 1
            elif (p[0]+dy, p[1]+dx) in g or (p[0]-dy, p[1]-dx) in g: return -1
        return hits
    def box(extra=()):
        xs = [p[0] for p in g] + [p[0] for p in extra]; ys = [p[1] for p in g] + [p[1] for p in extra]
        return min(xs), min(ys), max(xs)-min(xs)+1, max(ys)-min(ys)+1
    def put(w, x, y, d):
        for i, ch in enumerate(w):
            p = (x+i, y) if d == 0 else (x, y+i)
            g[p] = ch; dirs.setdefault(p, set()).add(d)
        placed.append((w, x, y, d))
    put(words[0], 0, 0, random.choice([0, 0, 1]))
    for w in words[1:]:
        if len(placed) >= need: break
        best = None
        for (px, py), ch in list(g.items()):
            for i, c in enumerate(w):
                if c != ch: continue
                for d in (0, 1):
                    x, y = (px-i, py) if d == 0 else (px, py-i)
                    h = fits(w, x, y, d)
                    if h < 1: continue
                    end = (x+len(w)-1, y) if d == 0 else (x, y+len(w)-1)
                    _, _, bw, bh = box([(x, y), end])
                    if bw > cols or bh > rows: continue
                    s = h*6 - bw - bh*1.1 + random.random()*3
                    if best is None or s > best[0]: best = (s, x, y, d)
        if best: put(w, *best[1:])
    x0, y0, bw, bh = box()
    return len(placed), bw, bh, [(w, x-x0, y-y0, d) for w, x, y, d in placed]

def build(letters, need):
    c = Counter(letters)
    out = ~mask(letters)
    pool = [w for w, m in ansm if not m & out and sub(w, c)]
    # Drop a plain plural when its singular is there too, so puzzles are not padded with S-words.
    pool = [w for w in pool if not (w.endswith('s') and w[:-1] in pool and random.random() < .7) or len(w) == len(letters)]
    if len(pool) < need: return None
    full = [w for w in pool if len(w) == len(letters)]
    best = None
    for _ in range(45):
        rest = [w for w in pool if w != full[0]]
        # weighting favours familiar and longer words, with variety
        rest.sort(key=lambda w: -(zipf_frequency(w, 'en') + .55*len(w) - .09*times[w] + random.random()*3))
        pick = rest[:need+4]; pick.sort(key=lambda w: -len(w) + random.random())
        n, bw, bh, pl = layout([full[0]] + pick, need, 9, 8)
        if n < need: continue
        s = bw*bh + abs(bw-bh)*3
        if best is None or s < best[0]: best = (s, pl)
    if not best: return None
    pl = best[1]; got = {p[0] for p in pl}
    return dict(l=letters, w=pl, x=sorted(w for w, m in validm if not m & out and w not in got and w not in BAD and sub(w, c)))

bases = {n: [w for w in sorted(ans) if len(w) == n and zipf_frequency(w, 'en') >= (3.6 if n < 7 else 3.5)] for n in (4, 5, 6, 7)}
for n in bases:
    seen, u = set(), []
    random.shuffle(bases[n])
    for w in bases[n]:
        k = ''.join(sorted(w))
        if k not in seen: seen.add(k); u.append(w)
    bases[n] = u
print({k: len(v) for k, v in bases.items()})
TOTAL, levels, fails = 1000, [], 0
while len(levels) < TOTAL:
    i = len(levels)
    if i < 3: n, need = 4, 3
    elif i < 15: n, need = 5, 4 + (i > 8)
    elif i < 60: n, need = (5, 6) if i % 5 == 0 else (6, 6)
    elif i < 200: n, need = (7, 7) if i % 5 == 4 else (6, 6 + i % 3)
    else: n, need = (7, 7 + i % 3) if i % 3 == 0 else (6, 7 + i % 2)
    lv = None
    while lv is None:
        if not bases[n]: n = 7 if n == 6 else 6; assert bases[n], i
        lv = build(bases[n].pop(), need)
        fails += lv is None
    levels.append(lv); times.update(p[0] for p in lv['w'])
# checks
for lv in levels:
    g = {}
    c = Counter(lv['l'])
    for w, x, y, d in lv['w']:
        assert sub(w, c)
        for j, ch in enumerate(w):
            p = (x+j, y) if d == 0 else (x, y+j)
            assert g.setdefault(p, ch) == ch and 0 <= p[0] < 9 and 0 <= p[1] < 8
    # every run of 2+ cells must be a placed word
    starts = {(x, y, d, len(w)) for w, x, y, d in lv['w']}
    for (x, y) in g:
        for d, (dx, dy) in enumerate(((1, 0), (0, 1))):
            if (x-dx, y-dy) in g: continue
            k = 0
            while (x+dx*k, y+dy*k) in g: k += 1
            assert k < 2 or (x, y, d, k) in starts
out = [f"{l['l']};{','.join(f'{w}{x}{y}{d}' for w, x, y, d in l['w'])};{','.join(l['x'])}" for l in levels]
json.dump(out, open(OUT, 'w'), indent=0)
print('fails', fails, 'bytes', sum(map(len, out)), 'left', {k: len(v) for k, v in bases.items()})
used = Counter(w for l in levels for w, *_ in l['w'])
print('distinct answers', len(used)); print(used.most_common(25))
short = sorted((w for w in used if len(w) <= 4), key=lambda w: zipf_frequency(w, 'en'))
print('ALL', ' '.join(sorted(w for w in used if len(w) > 4)))
print('ALL SHORT', ' '.join(sorted(w for w in used if len(w)==3)))
