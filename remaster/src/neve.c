/* neve.c — the snow that falls on a redrawn track. It travels at the end of the first block of the look's own sky file (tools/neve.py), which lands
 * anywhere in memory: one function, that never names a place of its own (tools/pista.py, anywhere). src/gancio.c calls it once a view, before trees and
 * ground take their share of the drawing memory. Only drawing: nothing the cars, the clock or the replays look at, and no random numbers.
 *
 * A flake keeps nothing: its place is its own fixed lot plus its speed times the step, folded into a box that goes with the camera. Two boxes: a small
 * one, thick, and a large one. It is drawn long, from where it is to where the eye had it a moment ago: at speed the snow comes at the driver. */
#include "neve.h"

/* The two decks of cloud of the look's sky (tools/cielo.py makes them of models 3 and 5 of the sky file, which the game draws only in bad weather): turned by the
 * race's own count of steps, so they keep nothing. The sky is already in the drawing order: the high deck goes behind the sun, the low one before it.
 * How fast is the sky's business: tools/cielo.py may give another LOW and HIGH (4096 = once round). */
#ifndef LOW
#define LOW time * 5 >> 2
#define HIGH time >> 1
#endif
static inline void clouds(View *v, s32 time) {
    s32 k, zoom = func_8002CCC0();
    if (zoom > 0x2E666) func_8002C7AC(0x2E666);        /* a far lens is held back for the sky, as the game does */
    for (k = 0; k < 2; k++) {
        Mesh *m = k ? D_800D6A98 : D_800D6A90;
        func_80016300(D_80010158, D_8005AE0C, (k ? (LOW) : 1400 + (HIGH)) & 0xFFF);
        func_80015F84(D_80010158, D_80010158, D_80056EA8);
        func_80015F84(D_80010158, D_80010158, v);
        func_800156BC(D_80010158);
        func_800159F8(0, 0, 0);
        func_80017958(m->data, (1 << v->shift) - 2 - k, m->n, 0x808080);
    }
    if (zoom > 0x2E666) func_8002C7AC(zoom);
}

/* On a disc of 60 pictures (tools/disco.py --sessanta) HALF is where src/cancello60.c says that this picture is the one between two steps: the flakes are half a step behind,
 * and how far the eye has gone is asked only of the whole ones. */
#ifdef HALF
#define EYE_MOVES (time != s->time && !half_)
#define BACK(v) - (half_ ? (v) >> 1 : 0)
#else
#define EYE_MOVES (time != s->time)
#define BACK(v)
#endif

#ifdef ONLY_CLOUDS                           /* a sky whose clouds turn where nothing falls (tools/neve.py, clouds) */
void neve(u8 *inside, s32 view, Foot *f) {
    Alive *alive = (Alive *)((u32)(D_800DEAF4 + 14 * D_800DEAC8 + 3) & ~3);
    if (alive->magic == MARK) clouds((View *)(inside - 0x84), alive->time);
}
#else
void neve(u8 *inside, s32 view, Foot *f) {
    View *v = (View *)(inside - 0x84);       /* the game's weather is given a place inside the view */
    Alive *alive = (Alive *)((u32)(D_800DEAF4 + 14 * D_800DEAC8 + 3) & ~3);      /* its count of the steps goes on during the countdown too */
    s32 time = alive->time;
    Seen *s = SEEN(f) + (view & 1);
    s32 *cam = (s32 *)&D_800DACEC[view];
    s32 i, k, x = cam[9] >> 9, y = cam[10] >> 9, z = cam[11] >> 9;
    s32 lens = -func_80015140(D_80049D50, v->high), many = func_80021120() > 1 ? FEW : MANY;
    s32 least = (u32)(func_8007CC38(view) - 1) < 3 ? 224 * 3 : 224 * 3 / 2;      /* from inside, none between the eye and the car */
    u32 *p, *order = D_8001019C;
#ifdef HALF
    s32 half_ = *(s32 *)HALF;
#endif
    if (alive->magic != MARK) return;
    clouds(v, time);
    p = D_80010008;
    if (EYE_MOVES) {                         /* how far the eye has gone in this step; a cut is not a movement */
        s->dx = x - s->x; s->dy = y - s->y; s->dz = z - s->z;
        if ((u32)(s->dx + 400) > 800 || (u32)(s->dy + 400) > 800 || (u32)(s->dz + 400) > 800) s->dx = s->dy = s->dz = 0;
        s->x = x; s->y = y; s->z = z; s->time = time;
    }
#ifdef HALF
    else if (half_ && (u32)(x - s->x + 400) <= 800 && (u32)(y - s->y + 400) <= 800 && (u32)(z - s->z + 400) <= 800) {
        x = (x + s->x) >> 1; y = (y + s->y) >> 1; z = (z + s->z) >> 1;      /* the game tells where the eye is at the step, and this picture is seen from halfway there */
    }
#endif
    func_80015F84(D_80010158, D_80056EA8, v);
    for (i = 0; i < 9; i++) D_80010158[i] >>= 2;       /* the next one takes 2 more: the chip then works in 1/128 of a metre */
    func_8002CC2C(D_80010158);
    func_8002CC0C(0, 0, 0);
    for (i = 0; i < many; i++) {
        u32 lot = (i + 1) * 0x9E3779B1u, lot2 = lot * 0x2C1B3C6Du ^ lot >> 15;
        s32 large = i & 3 ? 1 : 0, box = large ? 4096 : 1024, half = box >> 1;
        s32 vx = 3 + (lot2 & 3), vy = -6 - (lot2 >> 2 & 3), vz = 2 - (lot2 >> 4 & 3);
        s32 sway = D_80013140[(time * (24 + (lot2 >> 6 & 31)) + lot BACK(24 + (lot2 >> 6 & 31))) & 0xFFF] >> 10;      /* 12 cm */
        s32 a = ((lot >> 4) + vx * time BACK(vx) + sway - x - (cam[2] * half >> 16)) & (box - 1);
        s32 b = ((lot >> 18) + vy * time BACK(vy) - y - (cam[5] * half >> 16)) & (half - 1);
        s32 c = ((lot2 >> 12) + vz * time BACK(vz) - z - (cam[8] * half >> 16)) & (box - 1);
        s32 at, to, deep, dx, dy, len, w, far, light;
        a += (cam[2] * half >> 16) - half;
        b += (cam[5] * half >> 16) - (half >> 1);
        c += (cam[8] * half >> 16) - half;
        project(a, b, c, a + ((s->dx - vx) >> 2), b + ((s->dy - vy) >> 2), c + ((s->dz - vz) >> 2), &at, &to, &deep);
        far = large ? 224 * 32 : 224 * 8;
        if (deep < least || deep >= far || deep >= D_80049D48 * 4) continue;
        if ((u32)((s16)at + v->w / 2 + 12) > v->w + 24 || (u32)((at >> 16) + v->h / 2 + 8) > v->h + 16) continue;      /* from the middle of the view */
        w = (large ? 6 + (lot2 >> 24 & 3) : 3 + (lot2 >> 24 & 3)) * 28 * lens / deep;     /* sixteenths of a dot */
        light = 128;
        if (w < 24) { light = 32 + w * 4; w = 24; }
        if (w > 64) w = 64;                  /* a near flake stays a flake: 4 dots, never a blob */
        k = (far - deep) * 8 / far;          /* it comes out of nothing at the far side of the box */
        if (k < 2) light = light * (k + 1) >> 2;
        dx = ((s16)to - (s16)at) * 5 >> 3; dy = (to >> 16) - (at >> 16);
        len = (dx < 0 ? -dx : dx) + (dy < 0 ? -dy : dy);
        if (len > 80 || len < 2) { dx = 1; dy = 0; len = 1; to = at; }
        k = (dx < 0 ? -dx : dx) > (dy < 0 ? -dy : dy) ? (dx < 0 ? -dx : dx) : (dy < 0 ? -dy : dy);
        len = (len + k) >> 1;                /* near enough to the true length */
        if (len * 16 > w) light -= light * (len * 16 - w) / (len * 16 + w) >> 1;
        dx = dx * w / len; dy = dy * w / len;           /* half a flake along the way it goes, in 32nds of a dot */
        k = at >> 16; a = (s16)at; b = to >> 16; c = (s16)to;
#define AT(q, x, r) ((u32)((q) + (((x) * 8 / 5 + 16) >> 5)) & 0xFFFF) | (u32)(((r) + 16) >> 5) << 16
        k <<= 5; b <<= 5;
        p[1] = 0x2E000000 | light * 0x10101;
        p[2] = AT(a, -dx - dy, k - dy + dx);
        p[4] = AT(a, dy - dx, k - dy - dx);
        p[6] = AT(c, dx - dy, b + dy + dx);
        p[8] = AT(c, dx + dy, b + dy - dx);
        at = ART(f) + (lot2 >> 28 & 1) * 16;            /* the picture: its first dot, and the table of its colours */
        p[3] = at; p[5] = (at + 15 & 0xFFFF) | PAGE << 16; p[7] = at + 0xF00 & 0xFFFF; p[9] = at + 0xF0F & 0xFFFF;
        {
            u32 *slot = order + ((deep >> D_800101A4) - 1 & D_800101A0);
            p[0] = 0x09000000 | (*slot & 0xFFFFFF);
            *slot = (u32)p & 0xFFFFFF;
        }
        p += 10;
    }
    D_80010008 = p;
}
#endif
