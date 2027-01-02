/* vista.c — how far one sees on a redrawn track that asks for it ("vista" in tools/piste.py): woods and trees come out of a haze instead of jumping
 * out of nothing at 150 m. It goes in the stage file in the place of src/alive.c, which it carries inside, and like it names no place of its own.
 *
 * The game drops every triangle beyond the far limit (SLUS 80016B70) and starts its haze at 200 m, after it. Here the haze is the last 37 metres before
 * the limit, and the limit goes where the machine can take it: every picture tells how long it took (tools/disco.py puts the clock's reading in
 * D_80050824), the next one sees a little farther if there was time to spare, less if there was not. Never under the game's own 150 m, never over FAR.
 * Only by day (80 m at night stay), and only on 8 MB of memory: there the stage lands above a console's 2 MB. On a split screen too (, 31/12: the game cut it at 80 m there): one limit for the two
 * views, from the time both took; the low plants are there for whoever of the two is nearer.
 * The game puts its own numbers back at every start (SLUS/8001B300, GAME/8007ACC8), and here they change again. */
#include "alive.h"
#undef NEAR
#define NEAR (LOW << 16)                     /* the low plants, from corner to corner around a square */
#define DEEP (37 * 56)                       /* the haze, 1/56 of a metre: just over a power of two, or its steps would not reach the end (SLUS/80010248) */
#define FREE 0x7FFFFFFF
#ifndef FLOOR
#define FLOOR 150                            /* two on one screen: never nearer than this. a track may ask for less */
#endif
extern s32 D_800DACB4[];                     /* how far each view sees, 16.16 metres */
extern s32 D_80049D44, D_80049EAC;           /* where the haze begins, 1/56 of a metre; how many map squares are drawn at most */
extern s32 D_80056774, D_80056778;           /* the two limits no view goes beyond */
extern s32 D_80050824;                       /* the last picture, from the change on the screen to its last triangle: lines of the television, 526 are a thirtieth of a second */
void func_8002B01C(s32 from, s32 to, const u32 *colour);      /* the haze: the colour's high byte is how thick it ends */
u8 func_80021120(void);                      /* how many play */
s32 func_8001CB10(void);                     /* one after the other: one view */

static inline __attribute__((always_inline)) void alive(Alive *a);
#include "alive.c"

#define CAMERA(v) ((s32 *)((u8 *)&D_800DAD10 + 0x54 * (v)))      /* D_800DACE4[v]: where that view's camera is */
#ifdef GROW
/* The low plants of a square, a few at a time and not all together: whole within GROW metres of the camera, then
 * fewer and fewer (on the picture the same thickness: GROW / distance), down to none at the far limit. tools/pista.py makes one piece of each square, its biggest plants first,
 * and writes how many triangles it has in the place of "last". A plant goes only when eight must: the camera shakes. */
typedef struct { u32 tag; s32 at[3]; u8 *piece; u32 link; } Thing;
static inline __attribute__((always_inline)) void grow(Alive *a, s32 squares, s32 views) {
    Cut *q = (Cut *)((Top *)(a->c + a->crowds) + a->tops);
    s32 far = D_800DACB4[0] >> 16;
    for (; squares > 0; squares--, q++) {
        u32 *link = (u32 *)((u8 *)a + q->before);
        Thing *t = (Thing *)((u8 *)a + q->first);
        u16 *many = (u16 *)(t->piece + 0x10);
        u32 to = (u32)t;
        s32 n, d = 0x7FFF, v;
        for (v = 0; v < views; v++) {
            s32 e, x = (CAMERA(v)[0] - q->x) >> 16, z = (CAMERA(v)[2] - q->z) >> 16;      /* from the square's middle, then from its side */
            x = (x < 0 ? -x : x) - 32;
            z = (z < 0 ? -z : z) - 32;
            if (x < 0) x = 0;
            if (z < 0) z = 0;
            e = x > z ? x + (z * 3 >> 3) : z + (x * 3 >> 3);
            if (e < d) d = e;
        }
        if (d >= far) to = t->link;
        else {
            n = q->last;
            { s32 whole = views == 2 ? GROW / 2 : GROW; if (d > whole) n = n * whole * (far - d) / (d * (far - whole)); }
            n = (n + 1) & ~1;
            if (n > *many || n + 16 < *many || n == q->last) *many = n;
        }
        *link = (*link >> 24 << 24) | (to << 8 >> 8);
    }
}
#endif

void vista(Alive *a) {
    s32 far = D_800DACB4[0], spare = TIME - D_80050824, views = func_80021120() >= 2 && !func_8001CB10() ? 2 : 1, least = (views == 2 ? FLOOR : 150) << 16;
    if ((u32)a >= 0x80200000 && far >= least) {
        if (D_80056774 != FREE) {
            u32 colour = 0xFF000000 | COLOUR;
            D_80056774 = D_80056778 = FREE;
            func_8002B01C(150 << 16, 187 << 16, &colour);
            D_80056774 = D_80056778 = FREE;
            D_80049EAC = 32;
        }
        spare = spare > 16 ? 1 << 16 : spare > 0 ? 0 : spare < -24 ? -(12 << 16) : spare << 15;      /* a metre costs about two lines */
        far += spare;
        if (far > FAR << 16) far = FAR << 16;
        if (far < least) far = least;
        D_800DACB4[0] = far;
        if (views == 2) D_800DACB4[1] = far;
        D_80049D44 = (far * 7 >> 13) - DEEP;
    }
#ifdef GROW
    {
        s32 squares = a->squares;
        a->squares = 0;                      /* not whole squares on and off */
        alive(a);
        a->squares = squares;
        grow(a, squares, views);
    }
#else
    alive(a);
#endif
}
