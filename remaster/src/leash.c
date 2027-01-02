/* leash.c — the car's aerials, and the surf leash of the Terios, which is one of them. In the place of the game's own five routines
 * (GAME/80073130-80074060: lay on the ground, bend, every step, draw one, draw all): the same sums, made smaller, and what is left over is our
 * room. A game car's aerial is what it was: one saved race driven with the game's routines and with these, Focus and 205, 1701 steps each, the same swing,
 * the same lines and the same pictures, broken off on the ground too (, 28/12).
 * A CORD is an aerial whose colour, in the car's file, is whole (its last byte 0xFF: the game's all have 0x82 there and nobody reads it):
 * tools/nostre.py, `aerial`. It hangs towards the ground whatever the car does, it is drawn as a flat ribbon with a cuff at its end, in a race with
 * rivals too, and a car on its roof does not lose it: it is tied. */
#include "game.h"
typedef struct { s32 x, y, z; } Vec;
typedef struct { s32 m[3][3]; Vec at; } Mat;
typedef struct { Vec bend, tip; s32 vx, vz; u8 lost; } Sway;         /* lost: broken off, lying from `bend` to `tip` */
typedef struct { Vec base, way; s32 length; Col colour; } Aerial;    /* the car's file, item 0, section 3 */
typedef struct { u8 p0[0x78]; Mat place; u8 p1[0xB5 - 0xA8], seen; } Node;
typedef struct { u8 p0[0x47F], lost[4]; } Damage;
typedef struct { u8 b[0x54]; } View;
typedef struct {
    u8 p0[0x2A4]; Vec at; u8 p1[0x328 - 0x2B0]; Vec up; u8 p2[0x3C4 - 0x334]; Vec going; u8 p3[0x448 - 0x3D0]; Vec ground;
    u8 p4[0x6DC - 0x454]; Node *body, *parts; u8 p5[0x6F0 - 0x6E4]; Mat *turned; u8 p6[4]; Node *near; u8 p7[0xABA - 0x6FC]; s8 slot;
    u8 p8[0xAD0 - 0xABB]; s8 wheel[4]; u8 p9[0xAF2 - 0xAD4], off, inside[2]; u8 pA[0xB19 - 0xAF5], rolling, pB[2], ghost;
} Car;
extern s32 D_800D6EC0;                       /* the time of a step */
extern struct Shared {
    Sway **sways; u8 p0[0x4C]; s32 *many[8]; Aerial *aerials[23]; Car *car; Damage *damage; u8 p1[0x10EC]; Damage *damages[0xBE7]; Car *cars[8];
} D_800DA474;
typedef struct Shared Shared;
_Static_assert(__builtin_offsetof(Shared, aerials) == 0x70 && __builtin_offsetof(Shared, car) == 0xCC && __builtin_offsetof(Shared, damages) == 0x11C0 && __builtin_offsetof(Shared, cars) == 0x415C, "where they are");
extern u32 D_800504C4;                       /* what is being played; 0x1000: arcade */
extern View D_800DACEC[];
s32 func_80015140(s32, s32);                 /* a x b */
s32 func_80015190(s32);                      /* 1 / a */
void func_80015288(Vec *, const Vec *, const Mat *);
void func_80015580(Vec *, const Vec *, const Mat *);
void func_80016640(Vec *, const Vec *, s32); /* a vector x a number */
void func_800166BC(Vec *, const Vec *, s32); /* divided by */
s32 func_800166F8(const Vec *, const Vec *); /* how much of one is along the other */
s32 func_80016768(const Vec *);              /* its length */
void func_8002E218(Vec *, const void *);
s32 func_80034280(void);                     /* a random number */
void func_8003DC7C(const Vec *, const Vec *, const Col *, const Col *);     /* a line for this picture: 32 at most */
s32 func_8003E264(s32);                      /* how much nearer the next ones are drawn */
s32 func_8003E274(s32);                      /* how the next ones mix; for ours, CORD and CUFF */
s32 func_8009EC08(Vec *, Vec *, s16 *, s16 *, s32);      /* the ground under a point */
void func_800D3D18(Vec *);                   /* the wind */
u8 func_80021280(void);                      /* a race against computer cars */
void *func_80010288(void *, s32, s32);       /* a shape into the drawing order */
#define ONE 0x10000
#define FAR 0x320000                         /* 50 m: nothing beyond */
/* how a cord swings (times in 1/25 of a second, a step is 0.83 of them): the pull back to straight down (0.04: 5 radians a second, once in 1.3 s), what calms
 * it, how much it feels the car's own changes of speed against the air (192 = as a real one; more = livelier), how far it can go (0.75 = 32 degrees) */
enum { SWING = 0xA3D, CALM = 0x147A, LIVELY = 256 * 0x10000, WIDEST = 0xC000 };
/* where a cord goes in the drawing order (64 = one step of it, half a metre): in a rally a little nearer, or the wheel it hangs from hides its top; in the arcade
 * the game puts lines nearer than cars, and the leash of the car ahead showed through ours: farther */
enum { NEARER = 45, FARTHER = 1600 };
enum { SEE_THROUGH = 2, CORD = 4, CUFF = 8, PIECES = 5 };          /* 5 pieces x 6 cars = 30 lines of 32 */

static __attribute__((noinline)) void add(Vec *to, const Vec *a, const Vec *b) { s32 i; for (i = 0; i < 3; i++) (&to->x)[i] = (&a->x)[i] + (&b->x)[i]; }
static __attribute__((noinline)) void sub(Vec *to, const Vec *a, const Vec *b) { s32 i; for (i = 0; i < 3; i++) (&to->x)[i] = (&a->x)[i] - (&b->x)[i]; }
static void unit(Vec *v) { func_800166BC(v, v, func_80016768(v)); }
static void along(Vec *v, const Vec *n) { Vec t; func_80016640(&t, n, func_800166F8(v, n)); sub(v, v, &t); }      /* without what goes along n */
typedef struct { Car *car; Sway *s; Aerial *f; s32 many, tied; Vec air; } Hand;      /* the car in hand; `air`: how it goes past the car, in the car's axes */
static __attribute__((noinline)) Car *pick(Hand *n, s32 id) {
    Shared *g = &D_800DA474;
    Car *c;
    __asm__("" : "+r"(g));                   /* one address for all: shorter */
    n->car = g->car = c = g->cars[id];
    g->damage = g->damages[id];
    n->s = g->sways[c->slot];
    n->f = g->aerials[c->slot];
    n->many = *g->many[c->slot];
    n->tied = n->many && n->f->colour.a == 0xFF;
    return c;
}

/* the car is on its roof: the aerial breaks off and lies there */
static void lay(Hand *now, s32 i) {
    Vec n, d;
    s16 a = 0, b = 0;
    Car *c = now->car;
    Sway *s = now->s + i;
    Aerial *f = now->f + i;
    if (s->lost) return;
    func_80015288(&s->bend, &f->base, c->turned);
    add(&s->bend, &s->bend, &c->at);
    s->bend.y = func_8009EC08(&s->bend, &n, &a, &b, s->bend.y);
    func_80015288(&d, &f->way, c->turned);
    along(&d, &n);
    if (!func_80016768(&d)) {
        d.x = ONE; d.y = d.z = 0;
        along(&d, &n);
    }
    unit(&d);
    func_80016640(&d, &d, f->length);
    add(&s->tip, &s->bend, &d);
    s->lost = 1;
    D_800DA474.damage->lost[i] = 1;
}

static __attribute__((noinline)) void spring(s32 *at, s32 *speed, s32 push, s32 tied) {
    s32 v = *speed - (push >> tied * 6);
    v += func_80015140(D_800D6EC0, -func_80015140(tied ? SWING : 0x20000, *at) - func_80015140(tied ? CALM : 0x3333, v));
    push = *at + func_80015140(D_800D6EC0, v);
    if (tied && __builtin_abs(push) > WIDEST) v = 0; else *at = push;
    *speed = v;
}
static void bend(Hand *n, s32 i) {
    Sway *s = n->s + i;
    Vec a = n->air;
    if (s->lost) return;
    along(&a, &n->f[i].way);
    spring(&s->bend.x, &s->vx, a.x, n->tied);
    spring(&s->bend.z, &s->vz, a.z, n->tied);
    s->bend.y = ONE;
    if (n->tied && s->bend.z > 0) s->bend.z = s->vz = 0;           /* never forwards: the car is there */
}

static __attribute__((noinline)) s32 full(const s8 *w) { s32 i; for (i = 0; i < 4; i++) if (!w[i]) return 0; return 1; }
/* every step, every car (in the place of 80073538) */
void sways(const s16 *list, s16 many) {
    Vec wind, b, go;
    Hand n;
    s32 j, upset;
    func_800D3D18(&wind);
    while (--many >= 0) {
        Car *car = pick(&n, list[many]);
        if (car->ghost) continue;
        upset = !car->off && car->rolling && func_800166F8(&car->ground, &car->up) < -0xCCCC && !full(car->wheel) && !n.tied;
        if (!upset) {
            go = car->going;
            if (n.tied) {                    /* what is tied stays behind when the car turns, brakes, jumps: `tip`, no use to a cord, is the step before */
                sub(&b, &go, &n.s->tip);
                n.s->tip = go;
                func_80016640(&b, &b, LIVELY);
                add(&go, &go, &b);
            }
            func_80015580(&n.air, &go, car->turned);
            func_80016640(&b, &wind, func_80015140(0x4CCC, (func_80034280() & 0x7FFF) * 2) + 0xB333);
            func_80015580(&go, &b, car->turned);
            sub(&n.air, &n.air, &go);
        }
        for (j = n.many; --j >= 0;) if (upset) lay(&n, j); else bend(&n, j);
    }
}

/* how clear it is from there: 1 within 10 m, 0 at 50 */
static s32 fade(const Vec *a, const Vec *b) {
    Vec d;
    s32 l, i;
    sub(&d, a, b);
    for (i = 0; i < 3; i++) if (__builtin_abs((&d.x)[i]) > FAR) return 0;
    l = func_80016768(&d) - 0xA0000;
    return l > FAR - 0xA0000 ? 0 : l <= 0 ? ONE : ONE - func_80015140(l, 0x666);
}
/* an axis of the car, square to the way the aerial points */
static void across(Vec *to, const Vec *way, s32 i) {
    to->x = to->y = to->z = 0;
    (&to->x)[i] = ONE;
    if (!(&way->x)[i]) return;
    along(to, way);
    unit(to);
}
static __attribute__((noinline)) void draw(const Hand *now, s32 n, const Vec *eye, s32 seen) {
    Vec up, ex, ez, way, p, q, base, v;
    Car *car = now->car;
    Sway *s = now->s + n;
    Aerial *f = now->f + n;
    const Mat *m = car->near && car->near->seen ? &car->near->place : &car->body->place;
    s32 i, k, w, tied = now->tied, pieces = tied ? PIECES : 3;
    Col c __attribute__((aligned(4)));
    if (s->lost) p = s->bend;
    else {
        if (!seen) return;
        func_8002E218(&v, m);
        func_80015288(&p, &f->base, m);
        add(&p, &p, &v);
    }
    w = fade(&p, eye);
    if (!w) return;
    c.r = c.g = c.b = func_80015140(0x820000, w) >> 16;
    c.a = SEE_THROUGH;
    if (s->lost) { q = s->tip; func_8003DC7C(&p, &q, &c, &c); return; }
    v.x = func_80015140(s->bend.x, D_800D6EC0);
    v.y = s->bend.y;
    v.z = func_80015140(s->bend.z, D_800D6EC0);
    unit(&v);
    func_80016640(&v, &v, f->length);
    func_80015288(&up, &f->way, m);
    if (tied) { up.x = up.z = 0; up.y = -ONE; }
    k = func_80015190(pieces << 16);
    func_80016640(&up, &up, func_80015140(v.y, k));
    across(&ex, &f->way, 0);
    across(&ez, &f->way, 2);
    func_80016640(&ex, &ex, v.x);
    func_80016640(&ez, &ez, v.z);
    add(&ex, &ex, &ez);
    func_80015288(&way, &ex, m);
    base = p;
    for (i = 1; i <= pieces; i++) {
        w = func_80015140(k, i << 16);
        func_80016640(&ez, &way, func_80015140(w, w));
        add(&q, &base, &ez);
        func_80016640(&ex, &up, i << 16);
        add(&q, &q, &ex);
        if (tied) { *(u32 *)&c = *(u32 *)&f->colour; w = CORD; if (i == pieces) { c.g = 92; w |= CUFF; } func_8003E274(w); }       /* the cuff: orange */
        func_8003DC7C(&p, &q, &c, &c);
        p = q;
    }
    func_8003E274(SEE_THROUGH);
}

/* the aerials of every car in one player's picture (in the place of 80073E78) */
void draws(const s16 *list, s16 many, s32 view) {
    Vec eye;
    Hand n;
    s32 j, seen;
    func_8003E264(0);
    func_8003E274(SEE_THROUGH);
    func_8002E218(&eye, D_800DACEC + view);
    while (--many >= 0) {
        Car *c = pick(&n, list[many]);
        if (c->ghost || c->inside[view] || (func_80021280() && !n.tied)) continue;
        seen = (c->near && c->near->seen ? c->near : c->parts)->seen >> view & 1;
        for (j = n.many; --j >= 0;) draw(&n, j, &eye, seen);
    }
}

/* A line ready to be drawn (in the place of a call to 80010288 in SLUS/8003DFC0; `mark` = its two bytes of marks, whole): a cord becomes a ribbon,
 * as wide as it is near, lit on one side. The room for it is asked there: 0x24 bytes a line in place of 0x14. */
typedef struct { u32 tag, colour_a, a, colour_b, b, colour_c, c, colour_d, d; } Ribbon;     /* a point: y in the high half, x in the low */
void *ribbon(Ribbon *r, s32 depth, u32 mark) {
    if (mark & CORD << 8) {
        u32 a = r->a, b = r->b, light = r->colour_a & 0xFFFFFF;
        s32 x = (s16)b - (s16)a, y = ((s32)b >> 16) - ((s32)a >> 16), wide = 0x200 / (depth + 1) + 1;
        if (mark & CUFF << 8) wide *= 2;
        if (x * x > y * y) wide <<= 16;
        r->c = b;
        r->d = b + wide;
        r->b = a + wide;
        r->colour_c = light;
        r->colour_a = light | 0x38000000;
        r->colour_b = r->colour_d = light - (light >> 2 & 0x3F3F3F);
        ((u8 *)&r->tag)[3] = 8;
        depth += D_800504C4 & 0x1000 ? FARTHER : -NEARER;          /* too near: 80010288 leaves it out by itself */
    }
    return func_80010288(r, depth, mark >> 1 & 127);
}
