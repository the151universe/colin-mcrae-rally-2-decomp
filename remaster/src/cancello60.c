/* cancello60.c — always in memory on a disc of 60 pictures a second (tools/disco.py --sessanta), where the game wrote its list of the disc's files (SLUS, LISTING): the gate to
 * src/sessanta.c, and the tyres' marks. */
#include "game.h"
/* Where the race draws (GAME/8006E3AC). src/sessanta.c lies above what a race uses only with 8 MB of memory: with 2 the race draws as ever */
__asm__(".text\n.globl sixty_gate\n.set push\n.set noreorder\n.set noat\nsixty_gate:\n lui $8, %hi(D_80049D60)\n lw $8, %lo(D_80049D60)($8)\n lui $9, 0x8020\n sltu $8, $8, $9\n"
        " bnez $8, 1f\n nop\n j sixty\n nop\n 1: j func_8003459C\n nop\n.set pop");
s32 sixty_half;                              /* the picture being drawn is the one halfway between two steps */
void func_800CFE5C(s32 view); void func_800CF3AC(s32 view);
/* The marks are laid while drawing (GAME/80067518), and each has the number of its picture: two that are not in a row are not joined. So: one a step, as ever */
void sixty_marks(s32 view) { if (!sixty_half) { func_800CFE5C(view); func_800CF3AC(view); } }
