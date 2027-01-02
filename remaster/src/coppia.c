/* coppia.c — the lens of a view (, 31/12), in the place of GAME/8007CCAC, on 8 MB only. On a split screen each driver has half a picture, and the game made the best of it only with one above the other (a third
 * off the lens). Side by side one saw 39 degrees of road instead of 71: it felt shut in. Wider in both: the cars get smaller, nothing is stretched. */
#include "game.h"
/* The TV shows the game 16:9 and asks for it by writing one number, how wide the picture of the WHOLE screen is drawn (D_80056BB0, 0x19333 -> 0x12EEE). Each half has its own, which nobody wrote: in two everything was a third too wide
 *. Here the halves take the whole screen's, whatever it is; the sign is the mirrored track's and stays. */
extern s32 D_80056BB0;                       /* the whole screen's */
extern s32 *D_800DA270;                      /* the one being drawn: the whole screen, or a half */
extern s32 D_800DACB4[], D_800DAD8C[];       /* how far each view sees; its lens, 0.7 of the screen's width on every camera of the car */
u8 func_80021120(void), func_8006E194(void); s32 func_8001CB10(void), func_8001CB28(void);
void func_8002C7AC(s32 lens), func_8002C758(s32 far);
#ifndef SIDE
#define SIDE 14                              /* sixteenths of the lens: side by side, */
#define ABOVE 8                              /* one above the other (the game's: 10.7) */
#endif
void lens(u8 view) {
    s32 l = D_800DAD8C[view], w = D_80056BB0;
    if ((*D_800DA270 ^ w) < 0) w = -w;
    *D_800DA270 = w;
    if (func_80021120() >= 2 && !func_8006E194() && !func_8001CB10()) l = l * (func_8001CB28() ? ABOVE : SIDE) >> 4;      /* two on one screen, and not a replay */
    func_8002C7AC(l);
    func_8002C758(D_800DACB4[view]);
}
