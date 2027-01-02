/* tutti.c — all the records of a track as ghosts, together.
 * The game has places for six cars, and picture memory for three. These are not cars: only a shape in the scene, grey and half see-through, put at every step where its lap was. No physics, no sound, no
 * shadow, nothing to hit; some 110 triangles each. The ghost of the car one drives stays the game's (src/fantasma.h); here are the other cars' laps and CLAUDIO's, up to MOST.
 * This code is on the disc in /CMR2/GHOSTCAR.BFL (tools/tutti.py), with the cars' light models, their pictures and CLAUDIO's laps. src/scaffale.h reads the file in the countdown, puts the code here, at
 * ALL_AT in tools/disco.py, between the tables of src/sessanta.c and NEW_FILE, and calls all_begin(). New at every race: what is zero here is zero again.
 * A lap stays packed as it was on the card: its rows of knots are read on as the race goes, eight steps at a time. */
#include "game.h"
typedef struct Node { struct Node *link, *next, *child, *parent; void *data; s32 part; s32 base[12], local[12], world[12]; } Node;
extern const s16 D_80013140[];
#include "giri.h"
#define MOST 8
#define MODEL 0x1300
#define LAP 0x700                            /* OUT_MOST in src/fantasma.h */
#define PIC_X 896                            /* the two half pages every track leaves empty: 4 pictures of 32 x 62 in each, */
#define PIC_Y 256
#define PIC_H 62
#define TABLE_Y (PIC_Y + 2 * PIC_H)          /* and under them the one table of greys */
typedef struct { u32 magic, code, size; s32 laps; u32 lap; } Head;      /* then nothing: `cars` follows */
typedef struct { Head h; u32 car[20]; } File;
typedef struct { u32 bit; s32 order, rice, n, k[4]; } Row;      /* the four knots around now, k[3] the newest; n: how many were read */
typedef struct { Node *root; u32 lap[LAP / 4]; u32 from[ROWS]; Row row[ROWS]; s32 at, seen; u8 model[MODEL]; } One;
#define L(o) ((Lap *)(o)->lap)
const s32 all_keep = MOST * sizeof(One);
static const File *file;
static One *one;
static s32 n, done, step_;                   /* how many; how many are wholly ready; what is to be done for the next */
void func_80019B4C(void *to, const void *from, s32 size); void func_80028448(s32); void func_800286F4(s16 *rect, const void *from);
Node *func_800696F4(void); Node *func_8003166C(void *, Node *, s32); void func_8003285C(Node *); void func_8002E3A0(Node *, s32); void func_8002DC18(Node *, const s32 *at); void func_800327F4(s32); s32 func_80032804(void);

void all_begin(const void *read, void *keep) { file = read; one = keep; }

/* the laps with the car one drives: CLAUDIO's,
 * from the disc, and then every driver's best, from the second card, the fastest first. The record of this car is the game's own ghost: who holds it is not seen twice, all_step() */
static void put(const Lap *l) { func_80019B4C(one[n].lap, l, l->size); one[n].at = -1; one[n].seen = 0; one[n].root = 0; n++; }
static void choose(s32 track, s32 car) {
    const Lap *l = (const Lap *)((const u8 *)file + file->h.lap);
    s32 i;
    for (i = 0; i < file->h.laps && !n; i++, l = (const Lap *)((const u8 *)l + l->size)) if (l->laps == track && l->car == car) put(l);
}
static void folk(const u8 *from, const u8 *end, s32 car) {
    const Lap *l, *best;
    s32 last = -1;
    while (n < MOST) {
        best = 0;
        for (l = (const Lap *)from; (const u8 *)(l + 1) <= end && l->size >= sizeof(Lap); l = (const Lap *)((const u8 *)l + l->size)) {
            s32 t = l->time << 15 | l->name;     /* never two alike: one lap a driver */
            if (l->car == car && l->size <= LAP && l->every && t > last && (!best || t < (best->time << 15 | best->name))) best = l;
        }
        if (!best) return;
        put(best);
        last = best->time << 15 | best->name;
    }
}

/* ---- a row of knots, read on ---- */
static void next(One *o, Row *r) {
    Bits b = { (u8 *)(L(o) + 1), r->bit };
    s32 *k = r->k, v;
    u32 u = 0;
    if (r->n < r->order) v = (s32)(giro_get(&b, 18) << 14) >> 14;
    else {
        while (b.bit < (L(o)->size - sizeof(Lap)) * 8 && giro_get(&b, 1)) u++;
        u = u << r->rice | giro_get(&b, r->rice);
        v = u & 1 ? ~(u >> 1) : u >> 1;
        v += r->order == 1 ? k[3] : r->order == 2 ? 2 * k[3] - k[2] : 3 * k[3] - 3 * k[2] + k[1];
    }
    k[0] = k[1]; k[1] = k[2]; k[2] = k[3]; k[3] = v;
    r->n++;
    r->bit = b.bit;
}
static void begin(One *o, s32 i) {
    Row *r = &o->row[i];
    Bits b = { (u8 *)(L(o) + 1), o->from[i] };
    r->order = giro_get(&b, 2); r->rice = giro_get(&b, 4);
    r->bit = b.bit; r->n = 0;
}
static void rewind(One *o) {
    s32 i, j;
    for (i = 0; i < ROWS; i++) { begin(o, i); for (j = 0; j < 4; j++) next(o, &o->row[i]); }
    o->at = 0;
}

/* ---- its shape ---- */
static void build(One *o, s32 k) {
    static const u16 grey[16] = { 0, 0x8421, 0x8C63, 0x94A5, 0x9CE7, 0xA529, 0xAD6B, 0xB5AD, 0xBDEF, 0xC631, 0xCE73, 0xD6B5, 0xDEF7, 0xE739, 0xEF7B, 0xF7BD };      /* 1, 3, 5 ... 29 of 31, half see-through */
    const u32 *car = (const u32 *)((const u8 *)file + file->car[L(o)->car & 0x1F]);
    s16 r[4] = { PIC_X + 64 * (k >> 2) + 32 * (k & 1), PIC_Y + PIC_H * (k >> 1 & 1), 32, PIC_H }, t[4] = { PIC_X, TABLE_Y, 16, 1 };
    u16 *m = (u16 *)o->model;
    u8 *tri;
    s32 i, j, was = func_80032804();
    func_80019B4C(m, car + 1, car[0]);
    func_80028448(0);
    func_800286F4(t, grey); func_800286F4(r, (const u8 *)(car + 1) + car[0]);
    func_80028448(0);
    m[12] = 0x10 | r[0] >> 6; m[13] = TABLE_Y << 6 | PIC_X >> 4;
    tri = o->model + 0x18 + 4 + 0xBC * m[1] + 0x4C * m[2] + *(s32 *)(m + 8);
    for (i = *(s32 *)(m + 10) / 12; i > 0; i--, tri += 12) for (j = 0; j < 6; j += 2) { tri[j] += 128 * (k & 1); tri[j + 1] += PIC_H * (k >> 1 & 1); }
    func_800327F4(255);                      /* it is grey already */
    o->root = func_8003166C(m, func_800696F4(), 0);
    func_800327F4(was);
    func_8003285C(o->root);                  /* half see-through, as the game's own ghost */
    func_8002E3A0(o->root, 0);
}
/* once a picture of the countdown, a piece at a time. from, end: the drivers' laps, 0 = not read yet; asked once -> 1 = nothing more to do with what was given */
s32 all_tick(s32 track, s32 car, const u8 *from, const u8 *end) {
    static s32 theirs;
    One *o;
    if (!step_) { choose(track, car); step_ = 1; return 0; }
    if (from && !theirs) { theirs = 1; folk(from, end, car); return 0; }
    if (done >= n) return 1;
    o = &one[done];
    if (step_ < ROWS) {                      /* where the next row begins: after all of the one before */
        s32 i, k = giro_knots(L(o)->steps, L(o)->every);
        Row *r = &o->row[step_ - 1];
        if (step_ == 1) o->from[0] = 0;
        begin(o, step_ - 1);
        for (i = 0; i < k; i++) next(o, r);
        o->from[step_++] = r->bit;
        return 0;
    }
    build(o, done);
    rewind(o);
    done++; step_ = 1;
    return done >= n;
}

/* ---- the race: once a step. i: steps since the line, -1 = nobody is to be seen; holder: whose record the game's own ghost is ---- */
void all_step(s32 i, s32 holder) {
    One *o;
    s32 k, r, c, w[4], at, axes[9], place[3];
    s16 turn[3];
    for (k = 0, o = one; k < done; k++, o++) {
        r = i >= 0 && i < L(o)->steps && L(o)->name != holder;       /* at the end of his lap he is gone: they would all stand on the line */
        if (r != o->seen) { o->seen = r; func_8002E3A0(o->root, r ? 0xFF : 0); }
        if (!r) continue;
        at = i / L(o)->every;
        if (at < o->at) rewind(o);
        for (; o->at < at; o->at++) for (r = 0; r < ROWS; r++) next(o, &o->row[r]);
        giro_weights((i - at * L(o)->every) * (4096 / L(o)->every), w);
        for (r = 0; r < ROWS; r++) {
            const s32 *q = o->row[r].k;
            s32 v = (q[0] - q[1]) * w[0] + (q[2] - q[1]) * w[2] + (q[3] - q[1]) * w[3];
            if (r < 3) place[r] = (q[1] << PLACE) + (v << (PLACE - 12)); else turn[r - 3] = (q[1] << ANGLE) + (v >> (12 - ANGLE));
        }
        giro_axes(turn, axes);
        for (r = 0; r < 3; r++) for (c = 0; c < 3; c++) o->root->local[3 * r + c] = axes[3 * c + r];
        func_8002DC18(o->root, place);
    }
}
Node *all_who(s32 k, s32 *name) {            /* for the names over their roofs: 0 = he is not to be seen */
    if (k >= done || !one[k].seen) return 0;
    *name = L(&one[k])->name;
    return one[k].root;
}
const s32 all_most = MOST;
