/* alive.h — what moves on a redrawn track: written by tools/pista.py (alive) right after the stage's collision shapes. */
#pragma once
#include "game.h"
#define MARK 0x41564956                      /* "VIVA" */
typedef struct { Rect at; u8 frames, every, wait, now; u32 first; } Crowd;      /* a picture that changes: where, how many, steps each */
typedef struct { u32 corner; s16 x, far; u16 fast, turn; } Top;                 /* a corner of a tree's top: its place at rest, how far, how fast */
typedef struct { s32 x, z, before, first, last; } Cut;                          /* a map square with low plants: its near corner; in its list of objects, the link before them, their first and the link of their last, from here */
typedef struct { u32 magic; u16 crowds, tops; u32 time, back, squares, code; Crowd c[0]; } Alive;       /* then the tops, the squares, src/alive.c itself (code: how far on), the crowds' pictures */
extern s32 D_800DAD10, D_800DAD18;           /* where the first view's camera is, x and z */
#define NEAR (160 << 16)                     /* metres, from corner to corner around a square */
extern u8 *D_800DEAF4;                       /* the collision shapes of the stage's small objects */
extern s32 D_800DEAC8;                       /* how many */
