/* mescola.c — a wheel that passes from one ground to another takes the new grip little by little, over MESCOLA metres (16.16), not all in one step (tools/disco.py
 * --mescola=<metres>; without it nothing of this is on the disc). Always in memory, where the game wrote its list of the disc's files (SLUS/80033620-80033C78):
 * nobody goes there any more, the list is on the disc already made (tools/disco.py, index).
 *
 * The game's own routine (GAME/800CA400) goes on doing the sums. When the ground under a wheel changes, the difference between the numbers it had and the new
 * ones is put aside, and added back less and less as the wheel rolls. So nothing ever jumps, not even when a third ground comes before the end, and the digging
 * in of a wheel that spins goes on as always. Only the players' cars: the computer's have a routine of their own (GAME/800FCB88). */
#include "game.h"
#define NUMBERS 10
typedef struct { s32 x, y, z; } Vec;
typedef struct { u8 slow, fast; s32 tyre, load; } Tip;
typedef struct {
    u8 p0[0x60]; s32 grip[8][9];             /* the 4 wheels, then the 4 corners of the body: held and its share sideways, sliding and its share, drag, ... */
    Tip tip[4];                              /* tyre: the bonus of the tyre on this ground, added to the grip */
    u8 p1[0x2BC - 0x1B0]; Vec now[4], before[4];      /* where each wheel is, and where it was a step ago */
    u8 p2[0xA4A - 0x31C]; s16 ground[4]; u8 p3[0xABA - 0xA52]; s8 slot;
} Car;
typedef struct { s32 ground, left, step[NUMBERS]; } Wheel;        /* what it is on; metres still to roll; what was missing at the edge */
s32 func_80015140(s32, s32);                 /* a x b */
s32 func_80016768(const Vec *);              /* how long */
u8 func_80021120(void);                      /* players on the screen */
void func_800CA400(Car *, s32);

static Wheel wheels[2][4];

static s32 *number(Car *c, s32 wheel, s32 j) { return j < 9 ? &c->grip[wheel][j] : &c->tip[wheel].tyre; }

/* once a step, before the forces (src/panda.c, tyres). Almost always no wheel changes and none is on its way: then it costs four looks */
void rolling_grip(Car *c, s32 wet) {
    s32 i, j, k, all = (u32)c->slot < func_80021120() ? 4 : 0;
    Wheel *first = wheels[c->slot & 1], *w = first;
    for (i = 0; i < all; i++, w++) if (w->ground != c->ground[i]) {
        w->left = -1;                        /* just changed: the numbers of before, while they are still there */
        for (j = 0; j < NUMBERS; j++) w->step[j] = *number(c, i, j);
    }
    func_800CA400(c, wet);
    for (i = 0, w = first; i < all; i++, w++) {
        if (!w->left) continue;
        if (w->left < 0) {
            w->ground = c->ground[i];
            w->left = MESCOLA;
            for (j = 0; j < NUMBERS; j++) w->step[j] -= *number(c, i, j);
        } else {
            Vec gone = { c->now[i].x - c->before[i].x, c->now[i].y - c->before[i].y, c->now[i].z - c->before[i].z };
            w->left -= func_80016768(&gone);
            if (w->left < 0) w->left = 0;
        }
        k = func_80015140(w->left, PER_METRE);
        for (j = 0; j < NUMBERS; j++) *number(c, i, j) += func_80015140(w->step[j], k);
    }
}

/* a car is being placed: nothing is left from before */
void placed_grip(Car *c, s32 wet) {
    s32 i;
    func_800CA400(c, wet);
    if ((u32)c->slot < 2) for (i = 0; i < 4; i++) {
        wheels[c->slot][i].ground = c->ground[i];
        wheels[c->slot][i].left = 0;
    }
}
