/* neve.h — what src/gancio.c, src/neve.c and tools/neve.py share: the end of the first block of a redrawn track's sky file. */
#pragma once
#include "alive.h"
#define SNOW 0x4E455645                      /* "NEVE"; also in src/gancio.c */
#define MANY 420                             /* flakes round a camera; about half are before the eye */
#define FEW 120                              /* and with two views */
#define PAGE 0x2E                            /* page 0E, see-through by adding */
typedef struct { s32 x, y, z, time; s16 dx, dy, dz, pad; } Seen;       /* where a view's eye was, and its last step: 1/128 of a metre */
typedef struct { u32 magic; } Foot;          /* before it: how far back the code is, the picture of a flake (u, v, table of its colours), two Seen */
#define ART(f) ((u32 *)(f))[-2]
#define SEEN(f) ((Seen *)((u32 *)(f) - 2) - 2)
typedef struct { s32 lens[12]; u8 p[0x50]; s32 shift, q; s16 w, h; s32 wide, high; } View;     /* +88 its size in dots, +8C how much its pictures are stretched: a dot is 5/8 as wide as high */
typedef struct { s32 w[21]; } Placed;
extern Placed D_800DACEC[];                  /* the cameras: 3x3, then the place */
extern u8 *D_800D6A7C;                       /* the sky file, as read */
extern u32 *D_80010008, *D_8001019C;         /* free drawing memory; the drawing order, far to near */
extern s32 D_800101A0, D_80049D48, D_80049D50, D_80010158[], D_80056EA8[];
extern s8 D_800101A4;
extern const s16 D_80013140[];
s32 func_80015140(s32, s32); void func_80015F84(s32 *to, const s32 *, const void *);
void func_8002CC2C(const s32 *); void func_8002CC0C(s32, s32, s32);
typedef struct { s32 n, p[3]; u8 data[4]; } Mesh;                /* a model of the sky file, once loaded */
extern Mesh *D_800D6A90, *D_800D6A98;        /* its models 3 and 5 */
extern s32 D_8005AE0C[];                     /* straight up */
s32 func_8002CCC0(void); void func_8002C7AC(s32 zoom);
void func_80016300(s32 *to, const s32 *axis, s16 angle); void func_800156BC(const s32 *); void func_800159F8(s32, s32, s32);
void func_80017958(u8 *model, s32 place, s32 pictures, s32 colour);
s32 func_80021120(void); s32 func_8007CC38(s32 view);

/* two places through the 3D chip: where they fall on the screen (x low, y high), and how deep the first is */
static inline void project(s32 a, s32 b, s32 c, s32 d, s32 e, s32 g, s32 *at, s32 *to, s32 *deep) {
    a = (a & 0xFFFF) | b << 16; d = (d & 0xFFFF) | e << 16;
    __asm__(".set push\n.set noreorder\nmtc2 %3,$0\nmtc2 %4,$1\nmtc2 %5,$2\nmtc2 %6,$3\nnop\nnop\n.word 0x4A280030\n"
            "mfc2 %0,$12\nmfc2 %1,$13\nmfc2 %2,$17\nnop\n.set pop" : "=&r"(*at), "=&r"(*to), "=&r"(*deep) : "r"(a), "r"(c), "r"(d), "r"(g));
}
