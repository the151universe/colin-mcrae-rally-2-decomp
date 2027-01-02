/* nona.h — the few orders of SLUS that change for the ninth track alone (why: src/pages.c, before its #include): for src/pages.c, a race from the menus, and src/ancora.c, from one race to the next. */
#pragma once
#include "game.h"
#define THINGS_KEEP 65000                    /* 65535 at most (16 bits). The game looks at a ceiling only before each thing and each square, never inside: with too little room the race froze */
#define GROUND_KEEP 17400                    /* the last square may go over: this is its room, more than the dearest one */
#define NEAR 0x800F70C4                      /* src/near.c: tools/disco.py stops if it is elsewhere */
static const u32 ROOM[] = {                  /* where, the ninth's, the game's */
    0x80016DCC, 0x0C000000 | (NEAR & 0xFFFFFFF) >> 2, 0x0C005D7F,      /* jal near_whole    jal 800175FC    */
    0x80016B1C, 0x2631FFFD, 0x00000000,                                /* addiu $17,$17,-3  nop: a triangle of a dot and a half or less is not drawn (thousands of bytes a picture, 0.04% of the dots) */
    0x8002BE58, 0x34030000 | THINGS_KEEP, 0x00451823,                  /* ori $3,$0,keep    subu $3,$2,$5   */
    0x8002BE5C, 0x0043F023, 0x00031042,                                /* subu $30,$2,$3    srl $2,$3,1     */
    0x8002BE64, 0x00000000, 0x00A2F021,                                /* nop               addu $30,$5,$2  */
    0x8002C218, 0x24620000 | (-GROUND_KEEP & 0xFFFF), 0x00031040,      /* addiu $2,$3,-keep  sll $2,$3,1    */
    0x8002C21C, 0x00000000, 0x00431021,                                /* nop               addu $2,$2,$3   */
    0x8002C220, 0x00000000, 0x00021082 };                              /* nop               srl $2,$2,2     */
void EnterCriticalSection(void); void FlushCache(void); void ExitCriticalSection(void);
/* A console keeps instructions it has already read: FlushCache makes it forget them. The fast processor of the emulator (its PC one) keeps them translated, a run at a time from one
 * jump to the next, and FlushCache does not make it forget: it looks at a run again only when the run's FIRST word is written. So the words before each of ours are written again as they
 * are (the longest run has 110 before). Without: a rally after the ninth still jumped into near.c, by then written over by the rally, and stood on "loading". */
static void room9(s32 on) {
    const u32 *p; s32 i;
    for (p = ROOM; p < ROOM + 24; p += 3) {
        volatile u32 *q = (volatile u32 *)p[0];
        *q = on ? p[1] : p[2];
        for (i = 128; i; i--) { q--; *q = *q; }
    }
    EnterCriticalSection(); FlushCache(); ExitCriticalSection();
}
