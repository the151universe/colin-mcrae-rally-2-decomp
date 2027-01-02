/* cancello_primati.c — always in memory on a disc with the records by driver (tools/disco.py --record), where the game wrote its list of the disc's files (SLUS, LISTING):
 * the gate to src/primati.c, which lies above what a race uses only with 8 MB of memory; with 2 the race's own things are there, and all goes as ever
 * (the sign: where the first piece of the scene is, as in src/cancello60.c). */
#include "game.h"
#define GATE(name, with, without) ".globl " #name "\n" #name ":\n lui $8, %hi(D_80049D60)\n lw $8, %lo(D_80049D60)($8)\n lui $9, 0x8020\n sltu $8, $8, $9\n bnez $8, 1f\n nop\n j " #with "\n nop\n 1: j " #without "\n nop\n"
__asm__(".text\n.set push\n.set noreorder\n.set noat\n" GATE(gate_saver, prim_saver, saver) GATE(gate_lap, prim_lapped, rec_lap) ".set pop");
