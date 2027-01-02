/* sfondo.c — part of pages.c: what lives behind every page of the menus. The game fills the screen with one
 * colour, and only its main menu has something that moves: the line of small letters. sfondo() runs once a picture, just before the page is drawn, in the place of the call at FRONTEND/80065CE4.
 * What it queues in layer 1 is drawn before everything else: hills, all round, at night, and the lights of the cars.
 * The two he did not take, the real roads and the letters, are in git at 93f60a9. */
#include "sfondo.h"
typedef struct { s32 x, y; } Pt;
typedef struct { u32 tag, colour; s16 p[4][2]; } Quad;
extern Menu *D_80098848;                     /* the page that is open */
extern const s16 D_80013140[];               /* the sine, 4096 a turn, 16384 = 1 */
void *func_800100FC(s32 size); void func_80034D4C(u32 layer, void *packet);
void func_8008CF18(void);
static u32 beat;
#define MAIN_ ((Menu *)0x8009B75C)
#define SIN(a) D_80013140[(a) & 0xFFF]
#define COS(a) SIN((a) + 1024)
#define RGB(r, g, b) ((r) | (g) << 8 | (b) << 16)

static void quad(u32 colour, const s32 *a, const s32 *b, const s32 *c, const s32 *d) {
    Quad *q = func_800100FC(sizeof(Quad));
    q->tag = 5 << 24; q->colour = 0x28000000 | colour;
    q->p[0][0] = a[0]; q->p[0][1] = a[1]; q->p[1][0] = b[0]; q->p[1][1] = b[1];
    q->p[2][0] = c[0]; q->p[2][1] = c[1]; q->p[3][0] = d[0]; q->p[3][1] = d[1];
    func_80034D4C(1, q);
}
static void light_at(s32 x, s32 y, s32 r, u32 colour) {      /* a small lozenge */
    s32 a[2] = { x, y - r }, b[2] = { x + r, y }, c[2] = { x - r, y }, d[2] = { x, y + r };
    quad(colour, a, b, c, d);
}
static s32 runners(void) { return MAIN_->line[MAIN_->at].p[0] == 2 ? 6 : 1; }        /* six under Arcade, one elsewhere: as the game has it on its own line */
static void run(s32 (*place)(s32 at, Pt *)) {        /* the dots, each with its tail; `place` says where, and how large */
    s32 n = runners(), i, k;
    for (i = 0; i < n; i++) for (k = 5; k >= 0; k--) {
        Pt p;
        s32 at = beat * (44 + i * 3) + i * 5000 + (SIN(beat * 3 + i * 700) >> 5) - k * 260, r = place(at & 0xFFFF, &p), c = (D_80098848 == MAIN_ ? 208 : 152) - k * 14;
        if (r) light_at(X(p.x), Y(p.y), k ? r - (k > 2) : r, RGB(c, c + 8, c + 24));
    }
}
/* ---- the hills */
static s32 look_at;                          /* which way we look, 65536 all round */
static s32 crest(s32 n, s32 at) {            /* the height on the screen of hill n in a direction */
    s32 i = (at >> 8) & (HILL - 1), k = at & 255, h = hills[n][i] + ((hills[n][(i + 1) & (HILL - 1)] - hills[n][i]) * k >> 8);
    static const s16 foot[4] = { 420, 376, 332, 296 };
    return foot[n] - (h * 3 >> 2);
}
static void ridges(void) {
    static const u32 tint[4] = { RGB(48, 60, 84), RGB(54, 67, 91), RGB(60, 74, 98), RGB(66, 81, 105) };
    s32 n, i;
    look_at = beat * 3;
    for (n = 3; n >= 0; n--) {
        s32 first = (look_at & ~255) - 256, off = look_at & 255, a[2], b[2], c[2], d[2];
        a[0] = X(-10 - off * 10 / 256); a[1] = Y(crest(n, first)); c[0] = a[0]; c[1] = d[1] = D_80049A00->h;
        for (i = 1; i < 67; i++) {
            b[0] = d[0] = X(i * 10 - 10 - off * 10 / 256); b[1] = Y(crest(n, first + i * 256));
            quad(tint[n], a, b, c, d);
            a[0] = c[0] = b[0]; a[1] = b[1];
        }
    }
}
static s32 on_hill(s32 at, Pt *p) {          /* on the second hill, seen when it is on the screen */
    s32 d = (at * 2 - look_at) & 0xFFFF;
    if (d >= 64 * 256) return 0;
    p->x = d * 10 >> 8; p->y = crest(1, at * 2) - 2;
    return p->y < crest(0, at * 2) ? 3 : 0;  /* the nearest hill hides them */
}

/* ---- the page comes in: what it draws is moved sideways for a few pictures and slides to its place, from the right going in and from the left coming back.
 * One order to the drawing chip before the page's things and one after: the page itself knows nothing, and the buttons work from the first picture. */
static void shift(s32 by) {
    u32 *p = func_800100FC(8);
    p[0] = 1 << 24; p[1] = 0xE5000000 | (by & 0x7FF);
    func_80034D4C(0, p);
}
static s32 deep_of(Menu *m) { s32 n = 0; for (; m && n < 12; m = m->up) n++; return n; }
void sfondo_(void) {
    static const Col off = { 104, 120, 144, 255 };          /* the words that cannot be chosen now were the colour of the nearest hill */
    static Menu *page;
    static s32 step, way;
    Menu *m = D_80098848;
    s32 by = 0;
    beat++;
    if (m != page) { way = deep_of(m) >= deep_of(page) ? 1 : -1; step = page ? 0 : 9; page = m; }
    if (step < 9) { by = way * X((9 - step) * (9 - step) / 3); step++; }
    *(Col *)0x8009197C = off;
    ridges(); run(on_hill);
    if (by) shift(by);
    func_8008CF18();
    if (by) shift(0);
}
/* the game's stack is the 1 KB of fast memory: the hills do not fit there */
u32 wide[512];      /* measured 31/12 over random pages: 744 bytes used */
__asm__(
    ".set noreorder\n.globl sfondo\nsfondo:\n lui $t0, %hi(wide + 2016)\n addiu $t0, $t0, %lo(wide + 2016)\n"
    "sw $sp, 20($t0)\n sw $ra, 24($t0)\n jal sfondo_\n move $sp, $t0\n lw $ra, 24($sp)\n lw $sp, 20($sp)\n jr $ra\n nop\n.set reorder\n");
