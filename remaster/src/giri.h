/* giri.h — a lap as it was driven, small enough for the card: the ghost, a record looked at again, all the records of a track together.
 * Six rows of numbers: x, y, z and three angles. A knot every `every` steps of the race (30 a second), between the knots a smooth curve (Catmull-Rom). Only the knots are kept, as differences,
 * in Rice code. No game call in here: Whole numbers only, no division by a number that is not a step. */
#pragma once
#pragma GCC diagnostic ignored "-Wunused-function"      /* the race uses half of it, the card the other half */
#pragma GCC diagnostic ignored "-Wparentheses"
#define ROWS 6
#define PLACE 13                             /* a knot's place: 1/8 of 65536 */
#define ANGLE 4                              /* and its angle: 16 of 4096 a turn, 1.4 degrees */
#define ROUNDS 6                             /* the knots are moved so many times, that the curve passes near every step */
#define EVERY 8                              /* steps between two knots: at 12 a crash was 2.5 m off for a moment (CLAUDIO, Kenya); wider only where the card has no room, up to */
#define WIDEST 40
typedef struct { s32 at[3]; s16 turn[3]; } Step;      /* turn: never jumps by a turn from a step to the next (giro_turn) */
typedef struct { u16 size, steps, time, name; u8 car, every, automatic, laps; u16 day, split[4]; u16 sum; } Lap;      /* size: with this head, whole words; name as in Ninth (primati.h); sum: of all the rest */
_Static_assert(sizeof(Lap) == 24, "it lies on the card");
typedef struct { u8 *p; u32 bit; } Bits;

static s16 giro_turn(s32 a, s32 before) { return before + ((a - before + 2048 & 4095) - 2048); }
static s32 giro_knots(s32 steps, s32 every) { return (steps - 1) / every + 4; }
static void giro_weights(s32 u, s32 *w) {    /* u: 0-4096 between knot 1 and knot 2; sum 4096 */
    s32 u2 = u * u >> 12, u3 = u2 * u >> 12;
    w[0] = (-u + 2 * u2 - u3) >> 1; w[2] = (u + 4 * u2 - 3 * u3) >> 1; w[3] = (u3 - u2) >> 1;
    w[1] = 4096 - w[0] - w[2] - w[3];
}
/* one row, in its own unit, 16 times finer than a knot -> k[knots], 16 times finer too; move, sum: as many again, to work in. A round is ROUNDS times cheaper than the whole: the game does one a picture */
static s32 giro_value(const Step *s, s32 r) { return r < 3 ? s->at[r] >> (PLACE - 4) : s->turn[r - 3]; }
static void giro_first(const Step *s, s32 steps, s32 every, s32 r, s32 *k) {
    s32 n = giro_knots(steps, every), i, j;
    for (j = 0; j < n; j++) { i = (j - 1) * every; k[j] = giro_value(&s[i < 0 ? 0 : i >= steps ? steps - 1 : i], r); }
    k[0] = 2 * k[1] - k[2]; k[n - 1] = 2 * k[n - 2] - k[n - 3];
}
static void giro_round(const Step *s, s32 steps, s32 every, s32 r, s32 *k, s32 *move, s32 *sum) {
    s32 n = giro_knots(steps, every), i, j, a, u, w[4], part = 4096 / every;
    for (j = 0; j < n; j++) move[j] = sum[j] = 0;
    for (i = a = u = 0; i < steps; i++) {
        s32 e;
        giro_weights(u * part, w);
        e = giro_value(&s[i], r) - ((k[a] * w[0] + k[a + 1] * w[1] + k[a + 2] * w[2] + k[a + 3] * w[3] + 2048) >> 12);
        for (j = 0; j < 4; j++) { move[a + j] += e * w[j] >> 6; sum[a + j] += (w[j] < 0 ? -w[j] : w[j]) >> 6; }
        if (++u == every) { u = 0; a++; }
    }
    for (j = 0; j < n; j++) if (sum[j] > 7) k[j] += move[j] / sum[j];
}
static void giro_put(Bits *b, u32 v, s32 n) { while (n--) { if (!(b->bit & 7)) b->p[b->bit >> 3] = 0; b->p[b->bit >> 3] |= (v >> n & 1) << (b->bit & 7); b->bit++; } }
static u32 giro_get(Bits *b, s32 n) { u32 v = 0; while (n--) { v = v << 1 | (b->p[b->bit >> 3] >> (b->bit & 7) & 1); b->bit++; } return v; }
static u32 giro_fold(s32 d) { return d < 0 ? ~((u32)d << 1) : (u32)d << 1; }
/* a row of knots (their own unit): how many differences of differences, 2 bits; the Rice number, 4; the first ones, 18 each; the others. b->p 0: only counts */
static s32 giro_diff(const s32 *k, s32 i, s32 order) { return order == 1 ? k[i] - k[i - 1] : order == 2 ? k[i] - 2 * k[i - 1] + k[i - 2] : k[i] - 3 * k[i - 1] + 3 * k[i - 2] - k[i - 3]; }
static void giro_row(Bits *b, const s32 *k, s32 n) {
    s32 o, r, i, best = 0x7FFFFFFF, order = 1, rice = 0;
    u32 v;
    for (o = 1; o < 4; o++) for (r = 0; r < 14; r++) {
        s32 bits = 6 + 18 * o;
        for (i = o; i < n && bits < best; i++) bits += (giro_fold(giro_diff(k, i, o)) >> r) + 1 + r;
        if (bits < best) { best = bits; order = o; rice = r; }
    }
    if (!b->p) { b->bit += best; return; }
    giro_put(b, order, 2); giro_put(b, rice, 4);
    for (i = 0; i < order; i++) giro_put(b, k[i] & 0x3FFFF, 18);
    for (; i < n; i++) {
        v = giro_fold(giro_diff(k, i, order));
        for (r = v >> rice; r; r--) giro_put(b, 1, 1);
        giro_put(b, 0, 1); giro_put(b, v & ((1 << rice) - 1), rice);
    }
}
static s32 giro_unrow(Bits *b, u32 end, s32 *k, s32 n) {      /* 0 = it does not hold together */
    s32 i, order = giro_get(b, 2), rice = giro_get(b, 4);
    u32 v;
    if (!order) return 0;
    for (i = 0; i < n; i++) {
        if (b->bit >= end) return 0;
        if (i < order) { k[i] = (s32)(giro_get(b, 18) << 14) >> 14; continue; }
        for (v = 0; b->bit < end && giro_get(b, 1); v++);
        v = v << rice | giro_get(b, rice);
        k[i] = v & 1 ? ~(v >> 1) : v >> 1;
        k[i] += order == 1 ? k[i - 1] : order == 2 ? 2 * k[i - 1] - k[i - 2] : 3 * k[i - 1] - 3 * k[i - 2] + k[i - 3];
    }
    return b->bit <= end;
}
/* a whole lap, a piece at a time: steps -> to (its head filled but time, name, car...). work: 3 rows of giro_knots() numbers. Begin with row = round = 0 and `every`.
 * -> 0 = again, please; bytes; -1 = more than most */
typedef struct { s32 row, round, every; Bits b; } Packing;
static u32 giro_sum(const Lap *l) {
    const u16 *p = (const u16 *)l;
    u32 s = 0x4749, i;
    for (i = 0; i < l->size / 2; i++) if (p + i != &l->sum) s = ((s << 5 | s >> 11) ^ p[i]) & 0xFFFF;
    return s;
}
static s32 giro_pack(Packing *p, const Step *s, s32 steps, Lap *to, s32 most, s32 *work) {
    s32 i, n = giro_knots(steps, p->every);
    Bits count = { 0, 0 };
    if (!p->row && !p->round) { p->b.p = (u8 *)(to + 1); p->b.bit = 0; }
    if (!p->round) giro_first(s, steps, p->every, p->row, work);
    giro_round(s, steps, p->every, p->row, work, work + n, work + 2 * n);
    if (++p->round < ROUNDS) return 0;
    for (i = 0; i < n; i++) work[i] = (work[i] + 8) >> 4;
    giro_row(&count, work, n);
    if ((s32)(p->b.bit + count.bit + 7 >> 3) + (s32)sizeof(Lap) + 3 > most) return -1;
    giro_row(&p->b, work, n);
    p->round = 0;
    if (++p->row < ROWS) return 0;
    to->steps = steps; to->every = p->every;
    to->size = sizeof(Lap) + (p->b.bit + 7 >> 3) + 3 & ~3;
    for (i = p->b.bit + 7 >> 3; i < to->size - (s32)sizeof(Lap); i++) p->b.p[i] = 0;
    return to->size;
}
static Bits giro_begin(const Lap *l) { return (Bits){ (u8 *)(l + 1), 0 }; }
/* half the knots, where a lap is packed already: for a part of the card that is short of room. k: a row of knots -> its new size, 0 = as thin as it may be, or no shorter; then it is as it was */
static s32 giro_thin(Lap *l, s32 *k) {
    s32 n = giro_knots(l->steps, l->every), m = giro_knots(l->steps, 2 * l->every), pass, r, j, last, by;
    u32 end = (l->size - sizeof(Lap)) * 8;
    Bits in, out;
    if (2 * l->every > WIDEST) return 0;
    for (pass = 0; pass < 2; pass++) {       /* first only counted */
        in = giro_begin(l); out = (Bits){ pass ? in.p : 0, 0 };
        for (r = 0; r < ROWS; r++) {
            if (!giro_unrow(&in, end, k, n)) return 0;
            last = k[n - 1]; by = last - k[n - 2];
            for (j = 1; j < m; j++) k[j] = 2 * j - 1 < n ? k[2 * j - 1] : last + by * (2 * j - n);      /* the first knot is one before the lap */
            k[0] = 2 * k[1] - k[2];
            giro_row(&out, k, m);
            if (out.bit + 8 > in.bit) return 0;      /* it is written over the rows already read */
        }
    }
    l->every *= 2;
    for (j = out.bit + 7 >> 3; j & 3; j++) out.p[j] = 0;
    l->size = sizeof(Lap) + j;
    l->sum = giro_sum(l);
    return l->size;
}
/* and back, a row at a time: b as giro_begin() leaves it, k: a row of knots -> 0 = it does not hold together */
static s32 giro_open(const Lap *l, s32 r, Bits *b, s32 *k, Step *to) {
    s32 n = giro_knots(l->steps, l->every), i, a = 0, u = 0, w[4], part = 4096 / l->every, v;
    if (!giro_unrow(b, (l->size - sizeof(Lap)) * 8, k, n)) return 0;
    for (i = 0; i < l->steps; i++, to++) {
        const s32 *q = k + a;
        giro_weights(u * part, w);
        v = (q[0] - q[1]) * w[0] + (q[2] - q[1]) * w[2] + (q[3] - q[1]) * w[3];      /* from knot 1: never too large */
        if (r < 3) to->at[r] = (q[1] << PLACE) + (v << (PLACE - 12)); else to->turn[r - 3] = (q[1] << ANGLE) + (v >> (12 - ANGLE));
        if (++u == l->every) { u = 0; a++; }
    }
    return 1;
}
/* ---- the car's three directions (car +0x31C: nose, up, side, 65536 = 1) and the three angles, 4096 a turn: which way it points, how far the nose is up, how far it leans; also on its roof ---- */
#ifndef SINE
#define SINE(a) (D_80013140[(a) & 0xFFF] >> 2)      /* 4096 = 1; the game's table has 16384 (seen in the running game, 30/12: with 4096 the ghost was 16 times too long and flat) */
#endif
static s32 giro_angle(s32 y, s32 x) {        /* atan2; both at most 65536 */
    s32 a = 0, b = 1024, m, u = y < 0 ? -y : y, v = x < 0 ? -x : x;
    u >>= 1; v >>= 1;
    while (b - a > 1) { m = (a + b) >> 1; if (SINE(m) * v <= SINE(m + 1024) * u) a = m; else b = m; }
    if (x < 0) a = 2048 - a;
    return y < 0 ? -a : a;
}
static void giro_angles(const s32 *axes, s32 *angle) {      /* axes: nose, up, side */
    s32 a = 0, b = 1024, m, u = axes[1] < 0 ? -axes[1] : axes[1];
    while (b - a > 1) { m = (a + b) >> 1; if (SINE(m) * 16 <= u) a = m; else b = m; }
    angle[0] = giro_angle(axes[0], axes[2]);
    angle[1] = axes[1] < 0 ? -a : a;
    angle[2] = giro_angle(axes[7], axes[4]);
}
static void giro_axes(const s16 *angle, s32 *axes) {
    s32 sy = SINE(angle[0]), cy = SINE(angle[0] + 1024), sp = SINE(angle[1]), cp = SINE(angle[1] + 1024), sr = SINE(angle[2]), cr = SINE(angle[2] + 1024), i;
    s32 across[3] = { -cy * 16, 0, sy * 16 }, up[3] = { -(sp * sy) >> 8, cp * 16, -(sp * cy) >> 8 };
    axes[0] = cp * sy >> 8; axes[1] = sp * 16; axes[2] = cp * cy >> 8;
    for (i = 0; i < 3; i++) { axes[3 + i] = (cr * up[i] - sr * across[i]) >> 12; axes[6 + i] = (cr * across[i] + sr * up[i]) >> 12; }
}
