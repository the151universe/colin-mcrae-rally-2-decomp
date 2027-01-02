/* panda_service.c — the other paints of our cars in the service area, in the place of SETUP/80061190 (0x11C bytes), which nobody
 * calls: piece 11 of the car's file (only the colours) goes over the first paint each time that one is loaded. */
#include "game.h"
void func_80047508(void);
void func_80036570(void *picture, s32);
void func_80028448(s32);
void func_8005C44C(s32 player);
void *paint_of(s32 car, const u8 *key, s32 race);      /* src/moto_porta.c */

extern void *D_800790C0[12];                 /* each player's paint: the game clears twelve and uses four */
#define colours (&D_800790C0[8])
static void over(s32 player) {
    func_80036570(colours[player], 0x400);     /* nothing there: does nothing */
    func_80028448(0);
}
/* the player's car has just been read: the first player's paint is in already */
void service_read(s32 player) {
    colours[player] = paint_of(func_8001EA1C(player), func_8001E2B4(player), 0);
    if (!player) over(0);
    func_80047508();
}
/* another player's turn: the paint has just been loaded again */
void service_show(s32 player) { over(player); func_8005C44C(player); }
