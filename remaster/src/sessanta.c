/* sessanta.c — 60 pictures a second in the race, with the race itself as it was: 30 steps a second, the same to the bit.
 * The game draws once a step (GAME/8006E324 -> SLUS/8003459C). Here every step is drawn twice: first with everything that moves halfway between the
 * step before and this one, then as it is. What moves hangs from one list of scene nodes (D_80049D60): cars, wheels, camera, torn off pieces, crowd.
 * Before the halfway picture their places are swapped for the middle ones, after it they go back, so the race never sees them.
 * A step that finds no time for two pictures draws one, as before: the race never slows down for it.
 *
 * The app that runs the game may ask for 30 pictures a second, one a step as the game was: the word at ASK (CAP, below). It is read when a race starts and holds until the next start.
 *
 * tools/disco.py --sessanta puts it at the end of the menus' program, after everything the menus move (records()): it stays where it lands, above 2 MB of use and
 * below src/always.c; src/cancello60.c calls it.
 *
 * Time is counted in lines of the television, TV of them a refresh. A picture that is ready a little after its refresh began still goes on the screen in that refresh, and the next
 * starts that much later: so the two pictures of a step and the step itself must fit in two refreshes together, not each in its own. */
#include "game.h"
typedef struct Node { struct Node *link, *next, *child, *parent; void *data; s32 part; s32 base[12], local[12], world[12]; s32 pa8[3]; u8 type, allowed, b6, b7, seen, b9; u16 flags; } Node;
typedef struct { Node *n; s32 at[12]; } Kept;
extern Node *D_80049D60;
extern volatile s32 D_800499F0;              /* the screen refresh the next picture waits for */
extern volatile s32 D_800499F8;                       /* refreshes a picture lasts */
/* The game's stack is the 1 KB of fast memory and its drawing uses it all: our own things are on another one (STACK), and the drawing (SLUS/8003459C: every
 * view, then the picture before goes on the screen) is called with the stack exactly where it would have been. */
#ifndef STACK
#define STACK 0x801B7FE0
#endif
#define STR_(x) #x
#define STR(x) STR_(x)
u32 sixty_sp, sixty_ra;
u32 sixty_ours;
void draw(void *views);
__asm__(".text\n.set push\n.set noreorder\n.set noat\n.globl sixty\nsixty:\n lui $8, %hi(sixty_sp)\n sw $29, %lo(sixty_sp)($8)\n lui $8, %hi(sixty_ra)\n sw $31, %lo(sixty_ra)($8)\n"
        " lui $29, " STR(STACK) " >> 16\n jal two\n ori $29, $29, " STR(STACK) " & 0xFFFF\n"
        " lui $8, %hi(sixty_ra)\n lw $31, %lo(sixty_ra)($8)\n lui $8, %hi(sixty_sp)\n lw $29, %lo(sixty_sp)($8)\n nop\n jr $31\n nop\n"
        ".globl draw\ndraw:\n addiu $29, $29, -24\n sw $31, 20($29)\n lui $8, %hi(sixty_ours)\n sw $29, %lo(sixty_ours)($8)\n lui $8, %hi(sixty_sp)\n lw $29, %lo(sixty_sp)($8)\n"
        " jal func_8003459C\n nop\n lui $8, %hi(sixty_ours)\n lw $29, %lo(sixty_ours)($8)\n nop\n lw $31, 20($29)\n nop\n jr $31\n addiu $29, $29, 24\n.set pop");
s32 VSync(s32 mode);
s32 func_80016768(const s32 *v);             /* how long */
void func_800166BC(s32 *to, const s32 *v, s32 by);
extern volatile s32 D_80050824;              /* how long the last picture took, wait left out (tools/disco.py, stopwatch) */
extern volatile s16 D_80050820;                       /* the line counter at the last change of picture */
typedef struct { s32 at[60]; s32 more[6]; } Shadow;      /* a car's: the corners of the four wheels' patches and its own, where they lie on the road */
extern Shadow *D_800D729C;
extern s32 D_800D72A0;                       /* how many */
/* What the drawing itself moves on at every picture; the halfway one must leave it as it was, or it goes twice as fast (found by following every call of a view's drawing) */
extern u32 D_80058598;                       /* the last random number: the race asks for them too, and must get the same ones */
extern s16 D_800D6AAC;                       /* how far the clouds have turned */
extern s32 D_800D6B2C;                       /* how many places of the car can get muddy: with 0 no mud is thrown */
typedef struct { s32 pad[26], sun, pad2[4]; } Air;
extern Air D_800E422C[];                     /* a view's: how much of the sun's glare one sees */
extern Node *D_800DAD94[];                   /* a view's camera */
extern s32 D_800DAD8C[];                     /* and its lens: the replay's cameras at the roadside zoom at every step */
#define SUNK 0x3E80000                       /* with two players an object knocked down for one of them only is moved so far away between the two views (GAME/800A4054) */
extern s32 sixty_half;                       /* src/cancello60.c */
void sixty_marks(s32 view);
#define ASK (*(volatile u32 *)0x80017CB8)    /* written by the app only, never by us or the game: the last but one of the empty instructions of SLUS (src/who.c), before the word of src/modo.c */
#define CAP 0x151A001E                       /* 30 pictures a second; anything else = 60 */
u8 func_80021120(void);                      /* how many play */
extern s32 D_800DA2AC;                       /* the countdown, hundredths: from 1 to 500, there it stays; back to 1 at every start and restart (GAME/8006BB44, 8006CFCC) */
#define TV 263
#ifndef SPARE
#define SPARE 24                             /* lines a picture must seem to leave before its refresh is over */
#endif
#define MANY 1500
/* How far one sees (src/vista.c) goes by D_80050824, against its own TIME (465 or 478) of the 526 lines a step has. Drawn twice, a step's lines are those of the step and of both pictures,
 * and a metre costs about four and not two. So vista.c is told numbers that mean the same to it with either TIME: stay (463), a metre more (400), less (from 465 up, half a metre a line). */
#ifndef FULL
#define FULL 455                             /* lines a step and its two pictures may take before one sees less far */
#endif
#ifndef FULL_TWO
#define FULL_TWO 425                         /* and with two on the screen, whose pictures change more from one to the next */
#endif
#define STAY 463
#define JUMP (6 << 16)                       /* farther than this in one step = put somewhere else, not moved */
#ifndef TABLES
#define TABLES 0x801B8C00                    /* to 801DFC60 */
#endif
#define was ((Kept *)TABLES)                 /* at the step before, */
#define is (was + MANY)                      /* now */
#define CARS 8
#define wasdark ((s32 (*)[60])(is + MANY))  /* the shadows' corners at the step before, */
#define isdark (wasdark + CARS)              /* now */
s32 sixty_on = 1, sixty_single, sixty_late, sixty_halves, sixty_lost;
s32 sixty_steps, sixty_busy;                              /* the step is done and is being drawn: for the tests, that must not read half a step */
s32 sixty_capped;                            /* this race goes at 30 */
static s32 counted = 0x7FFFFFFF;             /* the countdown at the step before: it went back = a race starts */
s32 sixty_costs[3];                          /* the race's step, the picture after it without the step, the second picture */
static s32 last, end, owed, dark, lens[2];
static s32 count_, zero, before;             /* the refresh of the last change of picture, the line counter when that refresh began, and at the change */

static s32 lines(s32 from) { return (*(volatile u16 *)0x1F801110 - from) & 0xFFFF; }
static s32 show(void *views) {               /* a picture: how long it took, from the change before it to its last triangle */
    s32 now, line, took;
    draw(views);
    now = VSync(-1); line = D_80050820; took = D_80050824;
    if (((line - before) & 0xFFFF) > took + 6) zero = line;        /* it waited for the refresh: this is where it begins */
    else zero += TV * (now - count_);
    count_ = now; before = line;
    return took;
}

static inline s32 far_(s32 a, s32 b, s32 d) { a -= b; return a > d || a < -d; }

static void middle(s32 *to, const s32 *a, const s32 *b) {
    s32 r, i, v[3];
    if (far_(a[9], b[9], JUMP) || far_(a[10], b[10], JUMP) || far_(a[11], b[11], JUMP)) return;
    for (i = 9; i < 12; i++) to[i] = a[i] + ((b[i] - a[i]) >> 1);
    for (r = 0; r < 9; r += 3) if (far_(a[r], b[r], 0x18000) || far_(a[r + 1], b[r + 1], 0x18000) || far_(a[r + 2], b[r + 2], 0x18000)) return;      /* a wheel past half a turn */
    for (r = 0; r < 9; r += 3) {
        s32 big = 0;
        for (i = 0; i < 3; i++) { v[i] = a[r + i] + ((b[r + i] - a[r + i]) >> 1); big |= far_(a[r + i], b[r + i], 0x2000); }
        if (big) { i = func_80016768(v); if (i > 0x2000) func_800166BC(v, v, i); }
        to[r] = v[0]; to[r + 1] = v[1]; to[r + 2] = v[2];
    }
}

static s32 told(s32 took) {
    took -= func_80021120() < 2 ? FULL : FULL_TWO;
    if (took < -32) return 400;
    if (took <= 0) return STAY;
    return took > 96 ? 520 : 465 + (took >> 2);
}

/* The game puts the shadows on the road once a step (GAME/800BCF10), where the car is at the step: under a car drawn halfway they must be halfway too, or they jump back and forth */
static void shade(s32 count) {
    s32 c, i, k;
    for (c = 0; c < count; c++) {
        s32 *to = D_800D729C[c].at, *a = wasdark[c], *b = isdark[c];
        for (k = 0; k < 60; k += 12) {
            if (far_(a[k], b[k], JUMP) || far_(a[k + 1], b[k + 1], JUMP) || far_(a[k + 2], b[k + 2], JUMP)) continue;
            for (i = k; i < k + 12; i++) to[i] = a[i] + ((b[i] - a[i]) >> 1);
        }
    }
}

/* halfway between two lenses too, if it is the same camera: neither put elsewhere nor zoomed by more than an eighth at once */
static void zoom(const Node *n, const s32 *a, const s32 *b) {
    s32 v;
    for (v = 0; v < 2; v++)
        if (n == D_800DAD94[v] && !far_(a[9], b[9], JUMP) && !far_(a[10], b[10], JUMP) && !far_(a[11], b[11], JUMP) && !far_(lens[v], D_800DAD8C[v], lens[v] >> 3))
            D_800DAD8C[v] = lens[v] + ((D_800DAD8C[v] - lens[v]) >> 1);
}

static void changed(Node *n) { for (; n; n = n->parent) n->flags |= 1; }

void two(void *views) {
    Node *n;
    s32 i, j = 0, k, count = 0, now = VSync(-1), fresh = now - end < 8, twice, at, seen[2];
    s32 step = lines(before), cars = D_800D729C && (u32)D_800D72A0 <= CARS ? D_800D72A0 : 0;
    sixty_busy = 1;
    if (D_800DA2AC < counted) sixty_capped = ASK == CAP;
    counted = D_800DA2AC;
    if (sixty_capped) { draw(views); sixty_steps++; sixty_busy = 0; return; }      /* nothing else is touched: the lines in D_80050824 are the game's own, sixty_half stays 0 */
    for (n = D_80049D60; n && count < MANY; n = n->link) {
        Kept *o = is + count++;
        o->n = n;
        for (i = 0; i < 12; i++) o->at[i] = n->local[i];
    }
    for (k = 0; k < cars; k++) for (i = 0; i < 60; i++) isdark[k][i] = D_800D729C[k].at[i];
    seen[0] = D_800DAD8C[0]; seen[1] = D_800DAD8C[1];
    at = lines(zero) + sixty_costs[1];       /* when the first would be ready, and then the second */
    twice = at < 2 * TV - SPARE && (at < TV ? TV : at) + sixty_costs[2] < 3 * TV - SPARE && sixty_on && fresh && !owed;
    if (twice) {
        u32 luck = D_80058598;
        s32 sunk, mud = D_800D6B2C, sun[2] = { D_800E422C[0].sun, D_800E422C[1].sun };
        s16 clouds = D_800D6AAC;
        D_800D6B2C = 0;
        D_800499F0 -= 1;
        for (k = 0; k < count; k++) {
            Kept *o = is + k, *p = 0;
            for (i = j; i < last; i++) if (was[i].n == o->n) { p = was + i; j = i + 1; break; }
            if (!p) continue;
            zoom(o->n, p->at, o->at);
            for (i = 0; i < 12 && o->at[i] == p->at[i]; i++);
            if (i == 12) { o->n = (Node *)((u32)o->n | 1); continue; }           /* still: leave it alone */
            middle(o->n->local, p->at, o->at);
            changed(o->n);
        }
        if (dark == cars) shade(cars);
        D_800499F8 = 1;
        sixty_half = 1;
        sixty_costs[1] = show(views) - step;
        sixty_half = 0;
        D_800499F8 = 2;
        for (k = 0; k < count; k++) {
            n = is[k].n;
            if ((u32)n & 1) { is[k].n = (Node *)((u32)n & ~1); continue; }
            i = n->local[10] - is[k].at[10];
            sunk = i > SUNK / 2 ? SUNK : i < -SUNK / 2 ? -SUNK : 0;              /* moved away while drawing, and the game remembers that it is */
            for (i = 0; i < 12; i++) n->local[i] = is[k].at[i];
            n->local[10] += sunk;
            changed(n);
        }
        D_80058598 = luck; D_800D6B2C = mud; D_800D6AAC = clouds;
        for (i = 0; i < 2; i++) { D_800E422C[i].sun = sun[i]; D_800DAD8C[i] = seen[i]; }
        for (k = 0; k < cars; k++) for (i = 0; i < 60; i++) D_800D729C[k].at[i] = isdark[k][i];
        sixty_halves++;
        sixty_late += count_ - end >= 2;     /* it came out when the whole step should. The whole one is drawn all the same, and the refresh is given back later */
    }
    k = show(views);
    if (twice) sixty_costs[2] = k;
    else {                                   /* one picture: what two would take, a little less each time or a bad moment would last for ever */
        sixty_costs[1] = k - step;
        sixty_costs[2] -= sixty_costs[2] >> 3;
        if (sixty_costs[2] < sixty_costs[1]) sixty_costs[2] = sixty_costs[1];
        sixty_single++;
    }
    if (sixty_on) D_80050824 = told(step + sixty_costs[1] + sixty_costs[2]);
    sixty_costs[0] = step;
    for (k = 0; k < count; k++) { was[k].n = is[k].n; for (i = 0; i < 12; i++) was[k].at[i] = is[k].at[i]; }
    last = count;
    for (k = 0; k < cars; k++) for (i = 0; i < 60; i++) wasdark[k][i] = isdark[k][i];
    dark = cars; lens[0] = seen[0]; lens[1] = seen[1];
    now = VSync(-1);
    k = now - end - 2 + owed;                /* refreshes behind: the next step gives one back if it can, and it is not asked twice */
    if (sixty_on && fresh && k == 1 && !owed) { D_800499F0 -= 1; owed = 1; }
    else { if (fresh && k > 0) sixty_lost += k; owed = 0; }
    end = now;
    sixty_steps++;
    sixty_busy = 0;
}
