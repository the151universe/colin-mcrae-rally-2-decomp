/* alive.c — one step (a thirtieth of a second) of what moves on a redrawn track. Only pictures and drawn corners: nothing the cars,
 * the clock or the replays look at, and no random numbers (the game's own must come out in the same order). It travels in the stage's own file,
 * which lands anywhere in memory: one function, that never names a place of its own (tools/pista.py checks). */
#include "alive.h"
void func_800286F4(const Rect *to, const void *from);         /* Sony: a picture into picture memory, in line with the drawing */
extern const s16 D_80013140[];               /* the game's sines, 4096 a turn, 4096 high */

/* Its last part: grass, shrubs and stones are drawn only in the squares near the camera: all of them would take the machine more than a thirtieth of a
 * second. In a square's list they are one run (tools/pista.py puts them last in the file): the object before them points at their first,
 * or at what comes after their last. The high byte of a link is the object's light. */
void alive(Alive *a) {
    Crowd *c = a->c;
    Top *t = (Top *)(c + a->crowds);
    u8 *corners = (u8 *)a - a->back;
    s32 i, wind, x = D_800DAD10, z = D_800DAD18;
    Cut *q;
    for (i = a->crowds; i > 0; i--, c++) {
        if (--c->wait) continue;
        c->wait = c->every;
        if (++c->now >= c->frames) c->now = 0;
        func_800286F4(&c->at, (u8 *)a + c->first + c->now * (c->at.w * c->at.h * 2));
    }
    i = ++a->time;
    wind = 5000 + D_80013140[i * 11 & 0xFFF] / 2 + D_80013140[i * 27 & 0xFFF] / 4;       /* it comes and goes */
    for (i = a->tops; i > 0; i--, t++)
        *(s16 *)(corners + t->corner) = t->x + (t->far * (D_80013140[(a->time * t->fast + t->turn) & 0xFFF] * wind >> 12) >> 13);
    for (q = (Cut *)t, i = a->squares; i > 0; i--, q++) {
        u32 *link = (u32 *)((u8 *)a + q->before);
        u32 to = (u32)a + q->first;
        if ((u32)(x - q->x) >= NEAR || (u32)(z - q->z) >= NEAR) to = *(u32 *)((u8 *)a + q->last);
        *link = (*link >> 24 << 24) | (to << 8 >> 8);
    }
}
