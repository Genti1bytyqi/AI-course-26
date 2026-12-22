# Rotating Workforce Scheduling (RWS)
#
# n punëtorë punojnë sipas të njëjtit orar javor që rrotullohet:
# punëtori 1 bën javën 1, punëtori 2 javën 2, ... dhe pas javës së fundit
# kthehet te java 1. Pra orari është një varg ciklik me 7·n ditë.
#
# Ndërrimet: D = ditë, N = natë, - = pushim
# Kufizimet:
#   1. Kërkesa (demand): çdo ditë duhet saktë aq D dhe N sa kërkohet
#   2. Pas N s'mund të vijë D (s'ka pushim mjaftueshëm)
#   3. Blloku i punës: MIN_WORK..MAX_WORK ditë rresht
#   4. Blloku i pushimit: MIN_OFF..MAX_OFF ditë rresht
#   (2, 3, 4 vlejnë edhe në kalim nga java e fundit te java e parë - ciklik)
#
# Gjendja  : vargu i ndërrimeve të caktuara deri tani, p.sh. "DN-"
# Veprimet : cakto ndërrimin e ditës së radhës: D, N ose -
# Qëllimi  : të 7·n ditët e caktuara dhe të gjitha kufizimet e plotësuara
# Thellësia e pemës = 7·n (çdo nivel = një ditë)

# Ndërrimet, ditët e javës dhe kufijtë e blloqeve
SHIFTS = ["D", "N", "-"]
DAYS = ["Hë", "Ma", "Më", "En", "Pr", "Sh", "Di"]
MIN_WORK, MAX_WORK = 2, 5
MIN_OFF, MAX_OFF = 1, 3

# kërkesa për çdo ditë të javës: (sa D, sa N); pushimi = punëtorët - D - N
DEMAND = [(1, 1)] * 5 + [(1, 0)] * 2


def blocks(seq):
    """Ndan vargun në blloqe pune / pushimi: "DN--D" -> ["DN", "--", "D"]"""
    result = []
    for s in seq:
        if result and (result[-1][-1] == "-") == (s == "-"):
            result[-1] += s
        else:
            result.append(s)
    return result


# Kontrollon kufizimet 2, 3 dhe 4 mbi vargun (të plotë ose të paplotë)
def sequence_ok(seq, cyclic=False):
    if cyclic:
        # rrotullojmë vargun që të fillojë në fillim të një blloku,
        # kështu blloku që kalon nga java e fundit te e para numërohet i plotë
        starts = [i for i in range(len(seq)) if (seq[i - 1] == "-") != (seq[i] == "-")]
        if not starts:
            return False             # vetëm punë ose vetëm pushim
        seq = seq[starts[0]:] + seq[:starts[0]]
        pairs = zip(seq, seq[1:] + seq[0])
    else:
        pairs = zip(seq, seq[1:])

    # Kufizimi 2: pas N s'mund të vijë D
    for a, b in pairs:
        if a == "N" and b == "D":
            return False

    # Kufizimet 3 dhe 4: gjatësia e çdo blloku
    runs = blocks(seq)
    for i, run in enumerate(runs):
        if run[0] == "-":
            low, high = MIN_OFF, MAX_OFF
        else:
            low, high = MIN_WORK, MAX_WORK
        if len(run) > high:
            return False
        # blloku i fundit i vargut të paplotë mund të rritet akoma
        finished = cyclic or i < len(runs) - 1
        if finished and len(run) < low:
            return False
    return True


# Problemi për pemën e kërkimit (i njëjti interfejs si te 8-Puzzle)
class Workforce:
    def __init__(self, employees=3, demand=DEMAND):
        self.employees = employees
        self.demand = demand
        self.length = 7 * employees
        self.initial = ""

    def count(self, state, day, shift):
        """Sa herë është caktuar shift në këtë ditë të javës (në të gjitha javët)."""
        return sum(1 for i in range(day, len(state), 7) if state[i] == shift)

    # Sa herë kërkohet ky ndërrim në këtë ditë
    def needed(self, day, shift):
        d, n = self.demand[day]
        return {"D": d, "N": n, "-": self.employees - d - n}[shift]

    def successors(self, state):
        if len(state) == self.length:
            return []
        day = len(state) % 7
        result = []
        # Mbajmë vetëm ndërrimet e lejuara, kështu dega pritet herët
        for shift in SHIFTS:
            if self.count(state, day, shift) >= self.needed(day, shift):
                continue                         # kjo ditë e ka mjaft këtë ndërrim
            new = state + shift
            if not sequence_ok(new):
                continue
            # Në ditën e fundit kontrollojmë edhe kalimin ciklik
            if len(new) == self.length and not sequence_ok(new, cyclic=True):
                continue
            week = len(state) // 7 + 1
            result.append((f"J{week}{DAYS[day]}={shift}", new))
        return result

    def is_goal(self, state):
        return len(state) == self.length and sequence_ok(state, cyclic=True)

    def show(self, state):
        weeks = [state[i:i + 7] for i in range(0, len(state), 7)]
        return "|".join(weeks) if state else "(bosh)"


# Printon orarin si tabelë, një rresht për javë
def print_schedule(state):
    print("Java  " + " ".join(DAYS))
    for w in range(0, len(state), 7):
        print(f"{w // 7 + 1:4}  " + "  ".join(state[w:w + 7]))
