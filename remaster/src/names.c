/* names.c — a car's name, in the place of the game's own routine (SLUS/8001BFD8): the game's cars have a line of text in the menus and one
 * in the race, ours have a number of text of their own (our_name() in
 * always.c). By hand: 80 bytes of room, 88 from the compiler. */
#include "skins.h"
#define STR_(x) #x
#define STR(x) STR_(x)
__asm__(                                     /* 8001CA80: which program is on, 1 = the menus */
    ".set noreorder\n.globl car_name\ncar_name:\n addiu $sp, $sp, -24\n sw $ra, 20($sp)\n jal func_8001CA80\n sw $a0, 16($sp)\n"
    "lw $a0, 16($sp)\n lw $ra, 20($sp)\n slti $v1, $a0, " STR(CARS) "\n beqz $v1, 1f\n addiu $sp, $sp, 24\n"
    "addiu $v0, $v0, -1\n beqz $v0, 2f\n addiu $a0, $a0, 0x98\n addiu $a0, $a0, 0xC2 - 0x98\n"
    "2: j func_80034044\n nop\n 1: j func_80034044\n addiu $a0, $a0, " STR(OUR_TEXT) "\n.set reorder\n");
