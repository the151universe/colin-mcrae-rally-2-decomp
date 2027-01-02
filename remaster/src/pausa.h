/* pausa.h — the pages of the pause (GAME/8006384C, 80063A50) as src/modo.c and src/ancora.c use them. */
#pragma once
#include "game.h"
typedef struct Item { s32 text; s16 id; u8 flags; s8 type; s16 tag; u8 max, cur; s32 next; void *action; } Item;      /* flags: 1 can be chosen, 2 is shown */
typedef struct Page { s32 title; s16 id; s8 n, cur; struct Page *back; s32 flags; Item it[21]; void *open, *step, *draw, *close, *ops; } Page;
typedef struct { u8 p[0x1C]; Rect r; } Sprite;
_Static_assert(sizeof(Item) == 20 && __builtin_offsetof(Page, open) == 0x1B4, "SLUS/80045E28");
extern Page D_800D937C, D_800D91AC;          /* GAME/80063A50: the page of the options; the first page of the pause */
extern const Col D_800D6B5C, D_800D6B60, D_800D6B74;      /* chosen, not chosen, the veil over the race */
extern Sprite *D_800DA1F4, *D_800DA1F8;      /* the mark of a line: the chosen one's, the others' */
void func_80062424(Page *); void func_80066F84(Page *, u8); void func_80067054(Page *);      /* the game's: draws the page, opens it, its "ok" */
void func_80061844(void);                    /* the heading */
void func_8001C434(s32);
void func_80019B4C(void *to, const void *from, s32 size);
s32 func_80019CAC(s32 font, const void *text);
void func_800363B4(Sprite *, const Rect *from, const Rect *to, const Col *, s32, s32);
void placed(s32 font, const void *text, s32 x, s32 y, const Col *colour, s32 align);      /* always.c */
