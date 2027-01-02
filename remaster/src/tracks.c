/* tracks.c — always in memory, after resident.c: the hook of the tracks redrawn by tools/pista.py. The race asks once a step; a stage file
 * with our mark behind its collision shapes runs src/alive.c, which the
 * stage file brings along. */
#include "alive.h"
void EnterCriticalSection(void); void FlushCache(void); void ExitCriticalSection(void);
void func_800BB374(s16 *cars, s16 n);        /* shadows, lamps, weather of a step */

void scene(s16 *cars, s16 n) {
    Alive *a = (Alive *)((u32)(D_800DEAF4 + 14 * D_800DEAC8 + 3) & ~3);
    func_800BB374(cars, n);
    if (!D_800DEAF4 || a->magic != MARK) return;
    if (!a->time) {                          /* the code has just come off the disc */
        EnterCriticalSection(); FlushCache(); ExitCriticalSection();
    }
    ((void (*)(Alive *))((u8 *)a + a->code))(a);
}
