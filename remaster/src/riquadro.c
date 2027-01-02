/* riquadro.c — the arcade race's times, on a disc with the records by driver (tools/disco.py --record), in the place of src/panel.c, which stays for the
 * rally and for a console with 2 MB. Two boxes: at the top left what | who | time of the best with any car, with this car, and his own with
 * this car; under the clock (src/corner.c), as wide as it, the fastest lap of the session and the last one, without names.
 * The game's messages in the middle ("Fastest time", "Wrong way") go lower, below both boxes: they were half behind the left one.
 * It only draws: the three times are put in PRIM->shown by src/primati.c show(). In the menus' file, just before primati.c: nothing here may be written. */
#include "primati.h"
extern s32 D_800D71DC;                       /* best lap of this session */
extern Col D_800D7214, D_800D7218, D_800D7238;       /* words, box, times */
extern s8 D_800E14AC[];                      /* ticks left of the flash after a lap; the fastest, the last one flashes: */
extern u8 D_800E1470[], D_800E14CC[];
s32 func_80019CAC(s32 font, const void *text);      /* how wide */
u8 func_8001CAE0(void); u8 func_8001CEE4(void); u8 func_8001E3D4(u8); u8 func_8006E7E0(void);
s32 func_800CA0E4(s32); s32 func_800E8CB0(s32, s32);
void edge(void *list, const Rect *box, const Col *colour, s32 down, s32 more);      /* shared.c */
void panel(s32 p, Rect *at);
#define STEP 11                              /* a row; the last one is 2 more: the same air as above */
#define AIR 6                                /* at the sides, as in the box of the clock */
#define TIME 53                              /* as wide as a time */
#define WHO 63                               /* where the names start, after the longest label */
#define GAP 6                                /* between the widest name of the three and the times: the box is no wider than it needs */
#define SHORT 16                             /* a name of three letters: with no name at all the box is as wide as with this */
#define MESSAGE 0x12                         /* how the game writes them: in the middle, both ways */
enum { FIRST = 1, ODD = 2, LAST = 4 };

/* apart, so that a division never follows too soon the one before (tools/compila.py, check) */
static __attribute__((noinline)) s32 over(s32 a, s32 b) { return a / b; }
static __attribute__((noinline)) s32 rest(s32 a, s32 b) { return a % b; }
static u8 mix(s32 from, s32 to, s32 k) { return from + (to - from) * k / 16; }      /* k 4 = a quarter of the way: a beaten row is a little lighter, no more */

/* the name in the box is a SHORT one: the first letters of the name people read (src/always.c),
 * cut at a space if there is one; a nickname is already that name (src/pilots.c short_names). to: where the cut name goes, CUT + 1 */
#define CUT 5
static const u8 *real(const u8 *key, u8 *to) {
    Name *n = name_find(key);
    const u8 *s = n ? n->name : key;
    s32 i;
    for (i = 0; i < (n ? CUT : 3) && s[i] && s[i] != ' '; i++) to[i] = s[i];
    to[i] = 0;
    return to;
}

/* a row at r, which goes down by one. k: 0-4, how much it flashes. A row without a time has its dashes where the numbers would be */
static void row(Rect *r, s32 how, const void *label, const u8 *name, s32 time, s32 k) {
    static const u8 col[8] = { 1, 9, 16, 20, 28, 35, 39, 47 };
    void *list = D_80049A00->list;
    Col c = D_800D7218;
    s32 x = r->x + AIR, y = r->y + STEP + 1, i;
    u8 cut[CUT + 1];
    if (how & ODD) { c.r -= 5; c.g -= 5; c.b -= 5; }     /* every other row a shade darker */
    if (k) { c.r = mix(c.r, 0xFF, k); c.g = mix(c.g, 0xFF, k); c.b = mix(c.b, 0xFF, k); c.a = mix(c.a, D_800D7238.a, k); }
    r->h = how & LAST ? STEP + 2 : STEP;
    func_80036394(list, r, &c, 0);
    if (how & FIRST) edge(list, r, &c, 0, 0x28);
    if (how & LAST) edge(list, r, &c, r->h - 1, -0x28);
    func_80019DF0(0, label, x, y, &D_800D7214, 0x21);
    if (name) func_80019DF0(0, real(name, cut), x + WHO, y, &D_800D7214, 0x21);
    x = r->x + r->w - AIR;
    y -= 2;
    if (time > 0) {
        func_800264A0(D_80054B6C, "%.2d:%.2d.%.2d", rest(over(time, 6000), 100), rest(over(time, 100), 60), rest(time, 100));
        func_80019DF0(7, D_80054B6C, x, y, &D_800D7238, 0x24);
    } else for (i = 0; i < 8; i++) func_80019DF0(7, i == 2 ? ":" : i == 5 ? "." : "-", x - TIME + col[i], y, &D_800D7238, 0x21);
    r->y += STEP;
}

/* a race with the boxes of today: a rally, a track without records, the help to who is behind */
static s32 as_today(void) { return func_8001CAE0() == 3 || (u32)P_TRACK >= P_TRACKS || func_8001CEE4(); }

void message(s32 font, const void *text, s16 x, s16 y, const Col *colour, s32 how) {      /* where GAME/8008FA80 writes: prim_tick() changes its two calls */
    if (how == MESSAGE && !as_today()) y += D_80049A00->h >> 3;
    func_80019DF0(font, text, x, y, colour, how);
}

void riquadro(s32 p, Rect *at) {             /* in the place of panel(): prim_tick() changes the call */
    static const u8 what[3][9] = { "ALL CARS", "THIS CAR", "PERSONAL" };
    Screen *s = D_80049A00;
    Shown *w = PRIM->shown[p];
    Rect r;
    u8 cut[CUT + 1];
    s32 i, wide = SHORT, k = D_800E14AC[p] - 0x77, n = func_8001E3D4(func_8006E7E0() + p) ? 2 : 3;      /* a guest has nothing of his own */
    s32 half = at->w < s->w;                 /* two side by side: the game draws no box of times at all there (GAME/800B4CC8). Ours goes under the clock, its right side in line with it, in the place of the fastest and the last lap: no wider than half a screen holds */
    if (as_today()) { if (!half) panel(p, at); return; }
    if (k < 0) k = 0;
    if (k > 4) k = 4;
    r.x = at->x + ((s->w * 3) >> 6);
    r.y = at->y + (s->h >> 4);
    for (i = 0; i < n; i++) if (w[i].time) {
        s32 x = func_80019CAC(0, real(w[i].name, cut));
        if (x > wide) wide = x;
    }
    r.w = AIR + WHO + wide + GAP + TIME + AIR;
    if (half) { r.x = at->x + ((s->w * 0xAB9B) >> 16) - s->w / 2 + ((s->w * 0x4865) >> 16) + 1 - r.w; r.y += 32 + 3; }
    for (i = 0; i < n; i++, w++) row(&r, (i ? 0 : FIRST) | (i & 1) << 1 | (i == n - 1 ? LAST : 0), what[i], w->time ? w->name : 0, w->time, w->fresh ? k : 0);
    if (half) return;
    r.x = at->x + ((s->w * 0xAB9B) >> 16);   /* the box of the clock: src/corner.c */
    r.w = ((s->w * 0x4865) >> 16) + 1;
    r.y = at->y + (s->h >> 4) + 32 + 3;
    row(&r, FIRST, func_80034044(0x84), 0, D_800D71DC, D_800E1470[p] ? k : 0);
    row(&r, ODD | LAST, func_80034044(0xA5), 0, func_800E8CB0(p, func_800CA0E4(p)), D_800E14CC[p] ? k : 0);
}
