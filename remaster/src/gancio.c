/* gancio.c — always in memory, where a routine nobody calls was (108 bytes: so few that it is written by hand): the race draws its weather and then,
 * if the first block of the sky file ends with our mark, its own snow (src/neve.c). The processor has already forgotten what was in that memory before:
 * src/tracks.c does it at the first step, before the first picture.
 *     f = D_800D6A7C + *D_800D6A7C;  if (*f == SNOW) (f - f[-1])(view, number, f) */
__asm__(".set push\n.set noreorder\n.set noat\n.text\n.globl gancio\ngancio:\n"
        "addiu $29,$29,-24\nsw $31,20($29)\nsw $4,24($29)\njal func_800D3A98\nsw $5,28($29)\n"
        "lui $2,%hi(D_800D6A7C)\nlw $2,%lo(D_800D6A7C)($2)\nlw $31,20($29)\nlw $4,24($29)\nlw $5,28($29)\n"
        "beqz $2,1f\naddiu $29,$29,24\n"
        "lw $3,0($2)\nlui $8,0x4E45\naddu $6,$2,$3\nlw $3,0($6)\nlw $7,-4($6)\nori $8,$8,0x5645\n"
        "bne $3,$8,1f\nsubu $7,$6,$7\njr $7\nnop\n"
        "1: jr $31\nnop\n.set pop");
