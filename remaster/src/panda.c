/* panda.c — how OUR cars drive, the Panda and the Terios. It lives inside GAME/8008C50C (a car's figures),
 * in the place of its list of figures written number by number (8008C88C-8008CE50): the same figures are a table here,
 * and what is left over is our room. Only our cars (tools/nostre.py) are touched: every other car, replay and ghost drives as before. */
#include "game.h"
typedef long long s64;
#include "own.h"
typedef struct { s32 x, y, z; } Vec;
typedef union { Vec all; struct { s16 before, wheel[4], after; }; } Ground;      /* what is under each wheel */
typedef struct {
    u8 p0[0x1B5], handbrake, p1[0x1CC - 0x1B6]; s32 size[3];
    u8 p2[0x31C - 0x1D8]; Vec ahead, up, side; u8 p3[0x3C4 - 0x340]; Vec going;      /* going: 1 = 25 m/s */
    u8 p9[0x3E0 - 0x3D0]; s32 turning; u8 p4[0x718 - 0x3E4]; s32 shape[5], speed; u8 p5[0x73C - 0x730];
    s32 engine, engine_now, p744, revs; u8 p6[0xA48 - 0x74C]; Ground ground; u8 pA[0xABA - 0xA54]; s8 slot;     /* ground: under each wheel */
    u8 p7[0xAD4 - 0xABB]; s8 down; u8 p8[0xB19 - 0xAD5], rolling;                        /* down: how many wheels are on the ground */
} Car;
extern Car *D_800DB1CC;
extern s32 D_800DB050[];                     /* which car of the list is in each place */
s32 func_80015140(s32, s32);                 /* a x b */
s32 func_800166F8(const Vec *, const Vec *); /* how much of one is along the other */
void func_80016640(Vec *, const Vec *, s32); /* a vector x a number */
u8 func_80021280(void);                      /* a race against computer cars */
u8 func_80021120(void);                      /* players on the screen */
void func_800CA400(Car *, s32);

/* by base model (table D_80049160): size x3, weight and engine in one, how the body sits and leans (the 7th is two in one).
 * Packed: 16 bits a number and its 17th in `high`; the first size has 0x30000 more. In `high` also LEVELLED: the game's own levelling of the
 * computer's cars, which all race with the engine of the first model on four wheels */
#define LEVELLED 0x100
typedef struct { u16 low[8]; Engine engine; u16 high; } Model;
#define UP(n, i) (((n) >> 16 & 1) << i)
#define MODEL(a, b, c, w, d, e, f, g, limit, more) { { (a) & 0xFFFF, (b) & 0xFFFF, (c) & 0xFFFF, (d) & 0xFFFF, (e) & 0xFFFF, (f) & 0xFFFF, (g) & 0xFFFF, (u32)(f) >> 16 }, \
    { (w) & 0xFFFF, (w) >> 16, limit }, more | UP((a) - 0x30000, 0) | UP(b, 1) | UP(c, 2) | UP(d, 3) | UP(e, 4) | UP(g, 6) }
static const Model models[13] = {
    MODEL(0x426E9, 0x16B85, 0x1C51E, 0x3E8570A, 0x1CCCC, 0x8000, 0xCF5C3D70, 0x10CCC, 0x98B0, 0),
    MODEL(0x4451E, 0x15999, 0x1D70A, 0x400570A, 0x1CCCC, 0xF851, 0xCF5C570A, 0x1147A, 0x98B0, 0),
    MODEL(0x40F5C, 0x163D7, 0x1C51E, 0x3E85687, 0x1CCCC, 0x451E, 0xCF5C4CCC, 0x1147A, 0x98B0, 0),
    MODEL(0x44560, 0x15EB8, 0x1CFDF, 0x3E8570A, 0x1CCCC, 0x14CCC, 0xB0A34CCC, 0xFA9F, 0x98B0, 0),
    MODEL(0x40312, 0x14CCC, 0x1C51E, 0x3E8570A, 0x1C000, 0xCCCC, 0xE3D74CCC, 0x12DD2, 0x98B0, 0),
    MODEL(0x41C28, 0x154BC, 0x1D47A, 0x3E85C28, 0x1C000, 0x10000, 0xE3D74CCC, 0x12DD2, 0x98B0, 0),
    MODEL(0x3E3D7, 0x15EB8, 0x1C28F, 0x3A663D7, 0x1AE14, 0x9C28, 0xCF5C4CCC, 0xFAE1, 0x98B0, LEVELLED),
    MODEL(0x475C2, 0x1570A, 0x1C28F, 0x3C74A3D, 0x1E147, 0x1028F, 0xCF5C4CCC, 0xFAE1, 0x88B0, LEVELLED),
    MODEL(0x30083, 0x14041, 0x18000, 0x1BF3AE1, 0x13333, 0x4CCC, 0xB5C22666, 0xFA9F, 0x88B0, 0),
    MODEL(0x3B958, 0x15DB2, 0x1E041, 0x3456666, 0x1A666, 0x9999, 0xE3D74CCC, 0xE106, 0x98B0, LEVELLED),
    MODEL(0x3B333, 0x106A7, 0x1CF5C, 0x2DC570A, 0x1A666, 0x13333, 0xCA3D4CCC, 0xE106, 0x98B0, LEVELLED),
    MODEL(0x3D333, 0x15999, 0x1C312, 0x2FC75C2, 0x1A666, 0x9999, 0xE3D74CCC, 0xE106, 0x98B0, LEVELLED),
    MODEL(0x3EC49, 0x146A7, 0x1C28F, 0x34E570A, 0x1A666, 0x13333, 0xCA3D4CCC, 0xE106, 0x98B0, 0),
};
static s32 computer(const Car *c) { return c->slot && func_80021120() == 1 && func_80021280(); }     /* the game's own test */
static __attribute__((noinline)) const Own *own_of(const Car *c) {      /* 0 = not one of ours */
    u32 k = D_800DB050[c->slot] - PANDA;
    return k < ALL_CARS - PANDA ? own + k : 0;
}

/* -> the weight; in the high half, 1 = pulls with four wheels whatever the set-up says */
void moto_size(s32 *size, const Own *o);     /* src/moto_porta.c */
s64 figures(u32 kind) {
    Car *c = D_800DB1CC;
    const Model *m = models + kind;
    const Own *o = own_of(c);
    const Engine *e = &m->engine;
    s32 i, rival = computer(c), *to;
    for (i = 0; i < 8; i++) {
        to = i < 3 ? c->size + i : c->shape + i - 3;
        *to = m->low[i] + (m->high << (16 - i) & 0x10000);
    }
    c->size[0] += 0x30000;
    moto_size(c->size, o);
    if (o) e = &o->engine[rival];
    else if (rival && m->high & LEVELLED) e = &models->engine;
    c->engine = e->pull;
    c->revs = e->limit << 4 | 2;
    return (s64)(e != &m->engine) << 32 | (u32)e->weight << 16;
}

/* Our tyres, at every step. The game's own sum gives a wheel that slips forward almost nothing sideways, however good the
 * tyre (GAME/80085328: only the ratio of the two slips counts), so more grip does not hold a car with this engine: here
 * the car itself is brought back to where its nose points, and the turning the front tyres then give it alone is calmed
 * (without that it spins off the road; that alone, without the first, makes it slide more). Free when rolling; the Panda
 * also with the handbrake or a wheel in the air: the Terios is held there too, or it turns in the air and lands sideways.
 * What slows a car off the road is the ground's own number (its drag, D_800D8704): for the Terios another one is put there
 * while the game looks the grip up, and the true one back for dust and noise. */
void tyres(Car *c, s32 wet) {
    const Own *o = own_of(c);
    Vec there = c->ground.all, off;
    s32 lost, i;
    if (o && o->road) for (i = 0; i < 4; i++) c->ground.wheel[i] = o->road;
    func_800CA400(c, wet);
    if (o) c->ground.all = there;
    if (!o || c->rolling || (!o->road && (c->handbrake | (c->down ^ 4))) || computer(c)) return;
    lost = func_80015140(func_800166F8(&c->going, &c->side), o->grab);
    if (lost > o->most) lost = o->most;
    if (lost < -o->most) lost = -o->most;
    c->turning -= func_80015140(c->turning, o->calm);
    func_80016640(&off, &c->side, -lost);
    for (i = 0; i < 3; i++) (&c->going.x)[i] += (&off.x)[i];
}
/* rough ground (GAME/80076970: some edges of the road, some bushes) takes 3% of the speed at every step: not from the Terios */
void rough(Vec *going, const Vec *from, s32 left) {
    const Own *o = own_of((Car *)((u8 *)going - 0x3C4));
    if (!o || !o->road) func_80016640(going, from, left);
}
