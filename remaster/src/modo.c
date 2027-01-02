/* modo.c — RETRO or NEW graphics, chosen in the race: pause, osd page, the line "graphics". The game only says which: the app that runs it draws the new ones.
 * The word at MODE, the last of the 27 empty instructions of SLUS (src/who.c stops before it and before the word of src/sessanta.c), is what the app reads: 0x151A0000 retro, 0x151A0001 new, anything else = it touches
 * nothing. The choice is a bit of the game's own settings (D_8004C668, whose bits 18-31 nobody uses: 0 on every card there is = retro); src/always.c sees it change and saves it.
 * The pause's page is data the race builds again before every run: mode_tick() (once a picture, from src/primati.c) puts our line before "ok" and our routines in
 * its hooks. No code of the game is changed. In the menus' file, before primati.c: nothing here may be written. */
#include "pausa.h"
#define MODE (*(volatile u32 *)0x80017CBC)
#define RETRO 0x151A0000
#define NEW_BIT 20
#define TAG 151                              /* our line's */
extern u32 D_8004C668;
static u32 is_new(void) { return D_8004C668 >> NEW_BIT & 1; }
static void say(void) { MODE = RETRO | is_new(); }
static Item *ours(Page *m) {
    s32 i;
    for (i = 0; i < m->n; i++) if (m->it[i].tag == TAG) return &m->it[i];
    return 0;
}

void mode_open(Page *m, u8 back) {
    Item *o = ours(m);
    func_80066F84(m, back);
    if (o) o->cur = is_new();
}
void mode_step(Page *m) {                    /* at once, not at "ok" */
    Item *o = ours(m);
    if (o) D_8004C668 = (D_8004C668 & ~(1 << NEW_BIT)) | (o->cur & 1) << NEW_BIT;
    say();
}

static __attribute__((noinline)) s32 part(s32 all, s32 of) { return all * of / 480; }
/* as GAME/80062424, which knows no words but the game's; with six lines (a split screen) it starts higher, as the first page of the pause does */
void mode_draw(Page *m) {
    Screen *s = D_80049A00;
    Rect r = { 0, 0, s->w, s->h };
    s32 i, j, x, y = part(s->h, 170), shown = 0, left = s->w * 134 / 640;
    func_8001C434(0);
    func_80036394(s->list, &r, &D_800D6B74, 0);
    func_80036394(s->list, &r, &D_800D6B74, 0);
    func_80061844();
    for (i = 0; i < m->n; i++) shown += m->it[i].flags >> 1 & 1;
    if (shown > 5) y -= 28;
    r.x = s->w * 109 / 640;
    for (i = 0; i < m->n; i++) {
        Item *o = &m->it[i];
        const Col *c = m->cur == i ? &D_800D6B5C : &D_800D6B60;
        Sprite *mark = m->cur == i ? D_800DA1F4 : D_800DA1F8;
        const u8 *t, *under = 0;
        if (!(o->flags & 2)) continue;
        r.y = y - 8; r.w = D_800DA1F4->r.w; r.h = D_800DA1F4->r.h;
        func_800363B4(mark, &mark->r, &r, c, 0, 0);
        if (o->tag == TAG) { t = (const u8 *)"graphics"; under = (const u8 *)"RETRO OR NEW LOOK"; }
        else { t = func_80034044(o->id); if (o->tag >= 0) under = func_80034044(o->id + 1); }
        placed(1, t, left, y, c, 0x11);
        if (under) placed(0, under, left, y + part(s->h, 17), c, 0x11);
        for (x = left, j = 0; j < o->max; j++) {
            x += (s->w >> 6) + func_80019CAC(1, t);
            t = o->tag == TAG ? (const u8 *)(j ? "new" : "retro") : func_80034044((o->tag == 2 ? 0xA0 : 0x9E) + j);
            placed(1, t, x, y, o->cur == j ? &D_800D6B5C : &D_800D6B60, 0x11);
        }
        y += part(s->h, 54);
    }
    func_8001C434(0);
}

void mode_tick(void) {
    static const Item line = { .id = -1, .flags = 3, .type = 3, .tag = TAG, .max = 2 };
    Page *m = &D_800D937C;
    Item *last;
    say();
    if (m->draw != (void *)func_80062424 || m->open != (void *)func_80066F84 || m->back != &D_800D91AC || m->n != 5) return;      /* not the race, or done already */
    last = &m->it[4];
    if (last->action != (void *)func_80067054) return;
    func_80019B4C(last + 1, last, sizeof line);
    func_80019B4C(last, &line, sizeof line);
    last->cur = is_new();
    m->n = 6;
    m->open = mode_open; m->step = mode_step; m->draw = mode_draw;
}
