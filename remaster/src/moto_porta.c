/* moto_porta.c — the door to the two-wheeler, and the figures of our cars (src/panda.c has no room). In the place of the routines that wrote the list of the disc's files (LISTING in tools/disco.py).
 * The bike's own code (src/moto.c) is a piece of its car file: it is in memory, at MOTO_AT, only when a bike has been read for this race. */
#include "game.h"
#include "own.h"
const Own own[] = {
    [PANDA - PANDA] = { { { 0x75C2, 764, 0x98B0 }, { 0x570A, 1000, 0x98B0 } }, 0x2000, 0x1000, 0x2000, 0 },          /* the 205's; the game's own levelling */
    [TERIOS - PANDA] = { { { 0x4E00, 764, 0x6980 }, { 0x4E00, 764, 0x4000 } }, 0x5000, 0x3000, 0x2000, 47 },        /* slow: 150 km/h, 0-100 in 5 s. 47: grips as dry tarmac, holds nothing back, the same in the rain */
    [MOTO - PANDA] = { { { 0x9000, 300, 0x5800 }, { 0x9000, 300, 0x5800 } }, 0x9000, 0x6000, 0x3800, 0 },           /* light, quick, not fast; goes where its nose points */
};
extern s32 D_800DB050[];                     /* which car of the list is in each place */
void func_800A183C(s16 *, s16);              /* puts each car's body and wheels in the scene */
void moto_after(s16 *, s16);                 /* src/moto.c */
void EnterCriticalSection(void); void FlushCache(void); void ExitCriticalSection(void);
/* What makes it turn. The game gives every vehicle the same resistance to turning, whatever its size (car+0x3B8: 1, 2, 1), and the tyres push at the corners of the footprint: with corners
 * 1 m from the middle, not 1.9 as the Terios's, the same tyres turned it a third slower than any car. TURNS is its own number for that (2 = a car's). The front wheel follows a stick by SWIFT of what is missing at every
 * step and by BACK when it is let go (a car: 0.07, 0.2), arrows by PRESSED times a car's; and turns LOCK at most, 4096 = all round: a car's 682 is 60 degrees, a brake (40 km/h, 3/4 s of it: 54 against 71) */
#define TURNS 12
#define SWIFT 0x3000
#define BACK 0x6000
#define PRESSED 0x20000
#define LOCK 400
/* What its driver sees . The bike tips, the picture does not: the views hang from
 * the machine's own body, which on so narrow a footprint went over by 41 degrees in the views on board. And a view from behind swings round by 1/14 of what is missing at every step, for a car that turns a third slower than
 * this one: AFTER times as quick for it, so that it is behind the bike and looks down the road */
#define AFTER 0x20000
typedef struct { s32 x, y, z; } Vec;
typedef struct { u8 p0[0x3BC]; s32 turns; u8 p1[0x6F0 - 0x3C0]; s32 *real, *sprung; u8 p4[0x7B0 - 0x6F8]; s32 swift, back, pressed; u8 p2[0xA1C - 0x7BC]; s32 after; u8 p5[0xAB6 - 0xA20]; s16 lock; u8 p3[0xB20 - 0xAB8]; } Car;
extern Car *D_800D7064, *D_800DE5D0[];
extern s32 D_800DAC54[][12];                 /* the place and the directions each player's view follows */
u8 func_80021120(void);
void func_8002E188(s32 *, const s32 *);      /* copies nine directions and a place */
void func_8002E23C(Vec *, const s32 *); void func_8002E2CC(const Vec *, s32 *); void func_8002E314(const Vec *, s32 *); void func_8002E2F0(const Vec *, s32 *);      /* its way; its way, up and side put in */
void func_80016578(Vec *, const Vec *, const Vec *); void func_800166BC(Vec *, const Vec *, s32); s32 func_80016768(const Vec *);
static s32 *level(s32 *m, s32 who) {         /* the same way, uphill and down too, with the horizon flat */
    Vec a, u, s;
    s32 n;
    if (D_800DB050[who] != MOTO) return m;
    func_8002E23C(&a, m);
    s.x = -a.z; s.y = 0; s.z = a.x;          /* its way x the sky */
    if ((n = func_80016768(&s)) < 0x2000) return m;      /* on its tail: no horizon to speak of */
    func_800166BC(&s, &s, n); func_80016578(&u, &s, &a);
    func_8002E314(&u, m); func_8002E2F0(&s, m);
    return m;
}
s32 *from_behind(u8 who) { return who >= func_80021120() ? *(s32 **)((u8 *)D_800DE5D0[who] + 0x6DC) + 0x12 : level(D_800DAC54[who], who); }      /* in the place of GAME/8007D14C */
s32 *on_board(s32 *to, u8 who) { func_8002E188(to, D_800DE5D0[who]->sprung); return level(to, who); }      /* and of GAME/8007D66C */
void moto_drawn(s16 *list, s16 n) {
    s32 i;
    func_800A183C(list, n);
    if (*(const u16 *)(MOTO_AT + 2) != 0x27BD) return;      /* its code is not there: it goes like a car, and nothing stops */
    for (i = 0; i < n; i++) if (D_800DB050[list[i]] == MOTO) {
        Car *c = D_800D7064 + list[i];
        c->turns = TURNS; c->swift = SWIFT; c->back = BACK; c->pressed = PRESSED; c->lock = LOCK; c->after = AFTER;
        moto_after(list + i, 1);
    }
}
/* a bike's file is being read (paint_of()): its code goes where it runs. Written word by word: the emulator's fast processor looks again at a run of code when its first word is written (src/nona.h) */
static void moto_in(const u32 *code) {
    volatile u32 *to = (volatile u32 *)MOTO_AT;
    s32 i;
    for (i = 0; i < MOTO_SIZE / 4; i++) to[i] = code[i];
    for (; i < MOTO_SIZE / 4 + 64; i++) to[i] = 0;      /* what it remembers of each bike */
    EnterCriticalSection(); FlushCache(); ExitCriticalSection();
}
/* its footprint, metres: 2.00 x 1.10 x 0.70, from the first moment (src/moto.c keeps it: LONG, HIGH, WIDE) */
void moto_size(s32 *size, const Own *o) { if (o == own + MOTO - PANDA) { size[0] = 0x20000; size[1] = 0x1199A; size[2] = 0xB333; } }

/* The other paints of the Panda and of the bike: only the colours, laid over the first one once it is in. A Panda's pieces 11 and 12: the yellow, the yellow of a race. A bike's: its code (the heavier files), the blue and
 * the red one after the other. -> the colours this driver wants, 0 = the first paint. race: 0 = the service area, which wants the Panda's 11 alone */
void *func_80047524(void);                   /* the next piece of the car's file */
s32 skin_of(const u8 *key); s32 bike_of(const u8 *key);
void *paint_of(s32 car, const u8 *key, s32 race) {
    u32 *a = func_80047524(), *b = race || car == MOTO ? func_80047524() : 0;
    s32 k;
    if (car == PANDA) return a && skin_of(key) ? b ? b : a : 0;
    if (car != MOTO) return 0;
    if (race && a && *a >> 16 == 0x27BD) moto_in(a);      /* a routine begins so: the lightest file has none */
    k = b && b[0] == 0x10 ? bike_of(key) : 0;
    return k ? (u8 *)b + (k - 1) * (8 + b[2]) : 0;
}

/* the name of the engine's sound file (GAME/800C0300: the first player's car, whose sounds the whole race uses): the bike has its own (modelli/ancillotti/suono.py), its base model's is the Mini's */
u8 func_8006E7E0(void);
void engine_file(void *to, const void *format, const void *folder, const void *name) { func_800264A0(to, format, folder, func_8001EA1C(func_8006E7E0()) == MOTO ? (const void *)"anc" : name); }
