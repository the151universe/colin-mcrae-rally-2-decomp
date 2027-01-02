/* ancora.c — part of primati.c, in memory in the race too: Record Hunting from its first lap to the next race.
 * 1. It starts FAR metres before the line, on the road and looking along it: angle and speed at the line are the driver's. Until the line the lap's clock stands at zero, so the first lap counts whole.
 * 2. A record beaten: nothing stops, one drives on; the box says it, the lap is saved by itself. Start opens our page. Try again = the race's own restart in place; next random track = the next race is loaded at once, without the menus:
 *    it was chosen, and its files read, during the countdown of this one (scaffale.h).
 * Which: 1. the pairs nobody has a record of, by chance; 2. none left: those with fewer than FEW laps, everybody's together, the least driven; 3. all driven:
 * the car that on this track is slower, against the track's best, than it usually is on the others. Cars, never paints; only what is unlocked. */
#include "pausa.h"
#include "nona.h"
static s32 cup_place(s32 track) { s32 i = 0; while (i < HUNT->many && HUNT->turns[i] != track) i++; return i; }      /* which of the tournament's races is on that track */
#include "scaffale.h"
#define FEW 5
#ifndef FAR
#define FAR 120                              /* metres; as the road runs */
#endif
#define METRE 62045                          /* the game's units, 16.16 */
#define QUICK 0x60000                        /* a fade to black, and back: steps of the race, 30 a second, 16.16. The game takes 15 */
#define DEAF 10                              /* pictures the page does not listen, 30 a second: the finger is on the throttle, which is the same button */
typedef struct { s32 x, y, z; } Vec;
s32 func_80016768(const s32 *v);             /* how long */
void func_8001CFF4(s32 player, s32 car); void func_80020EF8(s32 race); void func_800217F8(void); void func_80021190(void); void func_8001CA90(s32 program); void func_8003408C(void (*)(void), s32);
void func_800CE074(s32 n, Vec *at); void func_800CE04C(s32 n, Vec *way);      /* the road: a point, and which way it goes there */
s32 func_800341D0(const u8 *text);           /* how many letters */
s16 func_800CA078(s32 car);                  /* the lap, -1 before the line */
s32 func_80066734(void); void func_800666DC(void); void func_8006688C(void);      /* is it paused; pause; go on */
void func_80066C98(void); void func_80066E04(void);                       /* restart; leave */
extern s32 D_800DB708[];                     /* how dark each one's view is, 0x10000 = black */
void func_80099F80(s32 car, s32 time, void (*when_black)(void), s32 how, s32, s32); s16 func_800A31F4(void);      /* to black and back */
void func_800BFE24(void); void func_800C775C(void); void func_800C3004(void);     /* the race's sounds stop, as when Start is pressed (GAME/8006AFA0) */
void func_80046734(Page *, const void *, s32, s32, void *back, s32, s32, s32, s32); void func_80046B24(Page *, const void *, s32, void *, s32); void func_80046D4C(Page *, const void *, s32, void *, s32, s32);
void func_800470E4(Page *, void *, void *, void *, void *); void func_800470FC(Page *, s32);
extern s32 D_800E2BA8; extern u32 D_800E2BAC; extern Vec *D_800DAF44; extern s16 *D_800DAF48;      /* is it a loop; the road's points; where the cars start, and turned how */
extern const s16 D_80013140[];               /* the sine, 4096 a turn, 4096 = 1 */
extern u32 D_800504C0; extern s32 D_80049258;                              /* the arcade group; the program wanted */
extern Page *D_800D6B4C, *D_800D6B50; extern u8 D_800D6B78;                /* the pause's page, the next one, whose pause it is */
extern struct { u8 p[0x7C]; s32 since; u8 q[8]; } D_800E9358[];          /* a car's lap: the race's clock when it began */
u8 func_800212B0(void);                      /* the time trial */
extern s32 D_800E9688[][12][5];              /* a car's laps: the race's clock at each checkpoint */

static s32 slowness(s32 t, s32 k) {          /* this record against the track's best, in ten-thousandths */
    u16 *at = HUNT->times[t];
    s32 i, best = at[k];
    if (!best) return 0;
    for (i = 0; i < P_CARS; i++) if (at[i] && at[i] < best) best = at[i];
    return at[k] * 10000 / best;
}
static s32 worse_than_usual(s32 t, s32 k) {
    s32 i, x, n = 0, sum = 0;
    for (i = 0; i < P_TRACKS; i++) if (i != t && (x = slowness(i, k))) { sum += x; n++; }
    return n ? slowness(t, k) - sum / n : 0;
}
static s32 worth(s32 t, s32 k) {             /* the lower the better; the three rules one after the other */
    s32 n = HUNT->driven[t][k];
    return !HUNT->times[t][k] ? -1 : n < FEW ? n : 1000000 - worse_than_usual(t, k);
}
#define TWO_PLAY (D_80050584.players > 1)     /* Single Race in two: the same run-up and the same page; each keeps his car, the next track is any other one, no page for a record */
/* The tournament. Alone every race is Single Race's own, which has no last lap: here it is told it has three; with two it is the
 * race of Single Race in two (mode 6). The finish and the page of the three laps are the game's. After them our page, then the next track as in Single Race, its files read ahead. A track is raced once: to try again is to start again from the first */
#define CUP (HUNT->cup)
#define CUP_LAPS 3
extern struct { s16 f0, lap; s32 f4[2]; s16 last, fE; s32 f10[3]; } D_800E2480[];      /* where a car is on the road; last: how many laps its race has */
_Static_assert(sizeof D_800E2480[0] == 28 && __builtin_offsetof(__typeof__(D_800E2480[0]), last) == 12, "GAME/800C974C");
static s32 cup_next(void) { s32 i = cup_place(P_TRACK) + 1; return i < HUNT->many ? HUNT->turns[i] : -1; }      /* -1 = this is the last */
static s32 cup_track(s32 t) { Hunt *h = HUNT; h->track = t; h->car = CUP & 2 ? h->rides[0][cup_place(t)] : func_8001EA1C(0); h->real = P_CAR(h->car); h->why = 1; h->laps = 0; h->any = 1; return 1; }
static s32 any_track(void) {
    Hunt *h = HUNT;
    s32 t, n = 0, now = P_TRACK, pick = now;
    for (t = 0; t < P_TRACKS; t++) if (t != now && h->open >> t & 1) {
        n++;
        h->dice = h->dice * 1103515245 + 12345;
        if ((h->dice >> 16) % n == 0) pick = t;
    }
    h->track = pick; h->car = func_8001EA1C(0); h->real = P_CAR(h->car); h->why = 1; h->laps = 0; h->any = 1;
    return 1;
}
s32 hunt_pick(s32 only_new) {                /* 1: a pair without a record, or nothing; 2: chosen while this one is being raced, that will have its record by then */
    Hunt *h = HUNT;
    Best b;
    s32 t, k, v, pass, best = 0, n = 0, last, pick = -1;
    if (CUP) return cup_next() >= 0 ? cup_track(cup_next()) : 0;
    if (TWO_PLAY) return any_track();
    last = h->any ? h->track * P_CARS + h->real : -1;
    for (t = 0; t < P_TRACKS; t++) for (k = 0; k < P_CARS; k++) h->times[t][k] = prim_car(t, k | WAY, &b);
    for (pass = 0; pass < 2 && pick < 0; pass++)         /* never the last one again, unless the rules leave no other */
        for (n = t = 0; t < P_TRACKS; t++) for (k = 0; k < P_CARS; k++) {
            if (!(h->open >> t & 1) || h->paint[k] < 0 || (!pass && t * P_CARS + k == last)) continue;
            v = worth(t, k);
            if (n && v > best) continue;
            if (!n || v < best) { best = v; n = 0; }
            n++;                             /* as many chances to each of the equal ones */
            h->dice = h->dice * 1103515245 + 12345;
            if ((h->dice >> 16) % n == 0) pick = t * P_CARS + k;
        }
    if (pick < 0 || (only_new == 1 && best >= 0)) return 0;
    if (last >= 0 && pick != last && best >= 0) {        /* the last one is still better by the rules, not only as good: least driven means least driven */
        t = last / P_CARS; k = last % P_CARS;
        if (h->open >> t & 1 && h->paint[k] >= 0 && (v = worth(t, k)) < best && v < FEW && (v >= 0 || only_new != 2)) { pick = last; best = v; }
    }
    h->track = pick / P_CARS; h->real = pick % P_CARS; h->car = h->paint[h->real];
    h->why = best < 0 ? 1 : best < FEW ? 2 : 3;
    h->laps = h->driven[h->track][h->real];
    h->any = 1;
    return 1;
}

static Pick turn_now(void) { Hunt *h = HUNT; return (Pick){ h->track, h->real, h->car, h->why, h->laps }; }
static void be(Pick t) { Hunt *h = HUNT; h->track = t.track; h->real = t.real; h->car = t.car; h->why = t.why; h->laps = t.laps; }
static void hunt_ahead(void) {               /* the one after this race is chosen now, and this one's stays what it is */
    Hunt *h = HUNT;
    Pick was = turn_now(), next;
    h->ahead = 0;
    if (!hunt_pick(2)) { be(was); if (CUP) S->want = 0; return; }
    next = turn_now(); be(was); h->then = next;
    h->ahead = 1;
    shelf_for(next.track, next.car);
}

/* from lap(), on the game's own stack: nothing is called */
static void hunt_lap(s32 track, s32 car, u32 time) {
    u16 *was = &HUNT->times[track][car];
    if (HUNT->known) HUNT->driven[track][car]++;       /* in every race, so that the numbers stay true when the menus are back */
    if (!HUNT->on || TWO_PLAY || CUP || !time || time >= NO_TIME || (*was && *was <= time)) return;
    *was = time;
}

/* ---- the start ---- */
static s32 turn(s32 a) { return D_80013140[a & 0xFFF]; }
__attribute__((noinline)) static s32 nearest(const Vec *to) {      /* the road's point */
    Vec at;
    s32 i, d, n = 0, best = 0x7FFFFFFF;
    for (i = 0; i < (s32)D_800E2BAC; i++) {
        func_800CE074(i, &at);
        at.x = (at.x - to->x) >> 4; at.y = 0; at.z = (at.z - to->z) >> 4;
        d = func_80016768(&at.x);
        if (d < best) { best = d; n = i; }
    }
    return n;
}
/* The track driven from its finish to its start: the road is one list of points, turned round about its first, the line, before anybody has read it; laps, checkpoints, which way is wrong and
 * where a car is put back all come from it. The two distances in a point's marks (how far one sees ahead, and behind: GAME/800C9C58) change places */
typedef struct { s32 x, z; u32 line : 2, front : 3, rear : 3, rest : 24; } Point;
extern Point *D_800E2BA4; extern s16 D_800E2BDC[];          /* the points; whose way the game remembers */
static void backwards(void) {
    s32 i, k, n = D_800E2BAC;
    for (i = 0; i <= n / 2; i++) {
        Point *a = D_800E2BA4 + i, *b = D_800E2BA4 + (i ? n - i : 0), t = *a;
        *a = *b; *b = t;
        for (k = 0; k < 2; k++, a = b) { u32 f = a->front; a->front = a->rear; a->rear = f; if (a == b) break; }
    }
    for (i = 0; i < 3; i++) D_800E2BDC[i] = -1;
}
/* This and the other routines that stand in the place of a call of the game's are written on the disc (tools/disco.py): written over the running program, once a picture, they came after the road was
 * loaded on six tracks of nine, and the first race from the menus started 6-15 m before the line */
void from_afar(void (*clean)(void), s32 how) {             /* in the place of the last call of GAME/800CD258: the start and the road are both here */
    Vec at, p, was, *start = D_800DAF44;
    s32 i, n, best, d, gone = 0, a, x, z, angle = 0;
    func_8003408C(clean, how);
    if (!HUNT->on || !start || !D_800E2BA8) return;
    n = nearest(start);
    func_800CE04C(n, &was);                  /* the road's way where the cars stood */
    if (HUNT->back) { backwards(); n = n ? D_800E2BAC - n : 0; }
    func_800CE074(n, &at);
    for (i = D_800E2BAC; i && gone < FAR * 16; i--) {
        Vec q = at;
        if (--n < 0) n = D_800E2BAC - 1;
        func_800CE074(n, &at);
        p.x = at.x - q.x; p.y = 0; p.z = at.z - q.z;
        gone += func_80016768(&p.x) / (METRE / 16);
    }
    start->x = at.x; start->z = at.z;
    func_800CE04C(n, &p);
    was.x >>= 8; was.z >>= 8; p.x >>= 8; p.z >>= 8;
    x = (was.x * p.x + was.z * p.z) >> 4; z = (was.z * p.x - was.x * p.z) >> 4;      /* cosine and sine of what is between the two, 4096 = 1 */
    for (best = -0x7FFFFFFF, a = 0; a < 4096; a++) if ((d = turn(a + 1024) * x + turn(a) * z) > best) { best = d; angle = a; }
    D_800DAF48[1] = D_800DAF48[1] + angle & 0xFFF;
}

/* With two the game does not take the start: it puts the cars at the two sides of the road's first point, ten metres back (GAME/800FC620, at the loading and at every restart). Here at the two sides of the start as
 * from_afar() left it, four metres each, the first driver where he always is */
void func_800FC620(s32 again);
#define GRID ((struct { s32 f0, f4; Vec pos[6]; s32 seg[6]; } *)0x800E2580)
void far_grid(s32 again) {
    Vec way, *start = D_800DAF44;
    s32 i, n, d;
    func_800FC620(again);
    if (!HUNT->on || !TWO_PLAY || !start || !D_800E2BA8) return;
    n = nearest(start);
    func_800CE04C(n, &way);
    for (i = 0; i < 2; i++) {
        d = i ? 4 : -4;
        GRID->pos[i].x = start->x + way.z * d; GRID->pos[i].z = start->z - way.x * d;
        GRID->seg[i] = n;
    }
}

/* A race against others has a tune for each track, the track's own number in MUSIC.XA; the number after the last, 8, is the menus'. The tracks we added have the ninth, that nothing in the game ever asked for. Six tenths of the menus' volume from the first note: the game itself says so for a race (GAME/8006EC18) and brings it back at that after a pause, but began it whole */
#define OUR_TUNE 9
void func_80039A94(const char *file, s32 volume, s32 speed, s32 tune, s32 again);
void race_tune(const char *file, s32 volume, s32 speed, s32 tune, s32 again) { func_80039A94(file, volume * 3 / 5, speed, tune < 8 ? tune : OUR_TUNE, again); }

/* The last thing the go asks before the music is whether there are others on the road. Alone in Arcade (mode 7: Single Race and the tournament) it was silent: now it has the track's tune too.
 * A rally's stage stays silent */
s32 func_80021280(void); u8 func_80021250(void);
s32 with_tune(void) { return func_80021280() || (func_800212B0() && func_80021250()); }

/* ---- the page ---- */
#ifndef NINTH_NAME
#define NINTH_NAME ""
#endif
extern const s32 D_8005AF94[];               /* the arcade tracks' names, as the loading screen has them (GAME/80067FA4) */
static Page ask;
const u8 *func_8001BFD8(s32 car);
static const char *const lines[][2] = { { "try again", "FROM THE RUN-UP, AT ONCE" }, { "next random track", "ANOTHER RECORD TO HUNT" }, { "keep driving", "STAY ON THIS TRACK" },
                                        { "options", "SCREEN, SOUND, VIBRATION" }, { "leave", "BACK TO THE MENUS" },
                                        { "watch again", "FROM THE START OF THE LAP" }, { "keep watching", "THE LAP GOES ON" }, { "start again", "FROM THE FIRST TRACK" } };      /* a record looked at */
#define SAYS(tag) lines[CUP && !(tag) ? 7 : !HUNT->watch ? (tag) : (tag) == 0 ? 5 : (tag) == 2 ? 6 : (tag)]
static void fade(void (*then)(void)) {       /* as the game's own restart does: 80066D10 */
    s32 i;
    if (HUNT->asking < DEAF) return;
    for (i = 0; i < func_800A31F4(); i++) func_80099F80(i, QUICK, i ? 0 : then, 3, 0, 0);
}
static void black_next(void) {
    Hunt *h = HUNT;
    if (h->ahead && h->open >> h->then.track & 1) { be(h->then); h->any = 1; h->next = 2; }
    else if (!hunt_pick(0)) { func_80066C98(); return; }
    else h->next = 1;
    h->ahead = 0;
    func_80066E04();
}
/* the tournament from its first track, same drivers and cars */
static void cup_zero(void) { func_80019B00(HUNT->laps3, 0, sizeof HUNT->laps3); cup_track(HUNT->turns[0]); HUNT->ahead = 0; HUNT->next = 1; }
static void cup_first(void) { cup_zero(); func_80066E04(); }
static void again(void) { fade(CUP ? cup_first : func_80066C98); }
static void other(void) { fade(black_next); }
static void leave(void) { fade(func_80066E04); }
static void stay(void) { if (HUNT->asking >= DEAF) func_8006688C(); }
static void ask_draw(Page *m) {
    Screen *s = D_80049A00;
    Rect r = { 0, 0, s->w, s->h };
    s32 i, y = s->h * 170 / 480, left = s->w * 134 / 640;
    func_8001C434(0);
    func_80036394(s->list, &r, &D_800D6B74, 0);
    func_80036394(s->list, &r, &D_800D6B74, 0);
    func_80061844();
    r.x = s->w * 109 / 640; r.w = D_800DA1F4->r.w; r.h = D_800DA1F4->r.h;
    for (i = 0; i < m->n; i++, y += s->h * 54 / 480) {
        const Col *c = m->cur == i ? &D_800D6B5C : &D_800D6B60;
        Sprite *mark = m->cur == i ? D_800DA1F4 : D_800DA1F8;
        r.y = y - 8;
        func_800363B4(mark, &mark->r, &r, c, 0, 0);
        placed(1, SAYS(m->it[i].tag)[0], left, y, c, 0x11);
        if (m->it[i].tag == 1 && TWO_PLAY && !HUNT->ahead) placed(0, "ANOTHER TRACK, SAME CARS", left, y + s->h * 17 / 480, c, 0x11);
        else if (m->it[i].tag == 1 && HUNT->ahead) {         /* which one it will be */
            s32 t = HUNT->then.track;
            u8 *q;
            func_800264A0(D_80054B6C, TWO_PLAY ? "%s" : "%s, %s", t == TRACKS ? (const u8 *)NINTH_NAME : func_80034044(D_8005AF94[t]), func_8001BFD8(first_of(HUNT->then.car)));
            for (q = D_80054B6C; *q; q++) if (*q >= 'a' && *q <= 'z') *q -= 32;
            placed(0, D_80054B6C, left, y + s->h * 17 / 480, c, 0x11);
        } else placed(0, SAYS(m->it[i].tag)[1], left, y + s->h * 17 / 480, c, 0x11);
    }
    func_8001C434(0);
}
static void ask_page(void) {         /* the pause is on: this page in the place of the game's first one, which is one line below */
    static void *const does[] = { again, other, stay, 0, leave };
    s32 i, stays = HUNT->watch || CUP ? 1 : 2;      /* its line */
    func_80046734(&ask, 0, 0, 0, 0, 0, 1, stays, 1);
    ask.n = 0;
    for (i = 0; i < 5; i++) if (i == 1 && (HUNT->watch || CUP)) continue; else if (does[i]) func_80046B24(&ask, lines[i][0], -1, does[i], i); else func_80046D4C(&ask, lines[i][0], -1, &D_800D91AC, 0, i);
    func_800470E4(&ask, 0, 0, ask_draw, 0);
    func_800470FC(&ask, 0);
    ask.cur = stays;
    D_800D91AC.back = &ask;
    D_800D6B50 = &ask;
    HUNT->asking = DEAF;                     /* he pressed Start himself: it listens at once */
}

/* every text of the pause and result pages (tools/disco.py), before placed(): the race's two larger letters have no capitals, and a driver's whole name has one («'ico» on the page of the laps) */
void func_800262DC(u8 *);
void lowered(s32 font, const void *text, s32 x, s32 y, const Col *colour, s32 align) {
    static u8 low[64];
    if (CUP) for (s32 i = 0; i < 2; i++) if (text == func_80034044(0x2B + i)) text = lines[7][i];      /* «restart championship»: as on the page of Start */
    for (s32 i = 0; i < 2; i++) if (text == func_8001E2B4(i)) { Name *n = name_find(text); if (n) text = n->name; }      /* the title of a replay, the tournament's table: his name, not his three letters («nik») */
    if (font && func_800341D0(text) < (s32)sizeof low) { func_800342C0(low, text); func_800262DC(low); text = low; }
    placed(font, text, x, y, colour, align);
}

/* the numbers of the needle dial (GAME/800C8848): the speed and the gears are white, and on snow or pale gravel they were gone. A dark edge under them, both sides */
void dial_text(s32 font, const void *text, s32 x, s32 y, const Col *colour, s32 align) {
    static const Col edge = { 0x08, 0x08, 0x14, 0xFF };
    func_80019DF0(font, text, x + 1, y + 1, &edge, align);
    func_80019DF0(font, text, x - 1, y, &edge, align);
    func_80019DF0(font, text, x, y, colour, align);
}

/* ---- the tournament's page ---- */
extern Page D_800DEF34, D_800DF104, D_800E04F4, D_800E0894, D_800E0A64;      /* after a race (GAME/800A99E8): the laps, a new record, the championship's points (now ours), what to do, start again? */
extern const Col D_800D7198, D_800D719C, D_800D71A4; extern u8 D_800D6BC1;    /* bright, dim, the veil; the race is left for good */
void func_800AA6AC(void); void func_800AA440(s32 goes_on, Page *before); void func_800B334C(void); void func_80099F44(s32, void (*)(void), s32, s32); void func_800CC958(s32 time, void *to);
s32 func_800E8CB0(s32 car, s32 lap); u8 *func_8006E800(void); void func_8003440C(void *, s32, s32, s32); void func_8006E094(void);
static void cup_dark(void) {
    s32 i;
    cup_zero();
    for (i = 0; i < *func_8006E800(); i++) func_8003440C(func_8006E800(), i, 1, 3);
    func_8006E094();
}
static void cup_again(void) { s32 i; for (i = 0; i < func_800A31F4(); i++) func_80099F44(i, i ? 0 : cup_dark, 0, 0); }
static void cup_draw(Page *m) {
    Screen *s = D_80049A00;
    Rect r = { 0, 0, s->w, s->h };
    s32 t, n, p, y = s->h * 128 / 480, players = TWO_PLAY ? 2 : 1, sum[2] = { 0, 0 };
#define ACROSS(p) (s->w * ((p) == players - 1 ? 610 : 430) / 640)
    func_8001C434(0);
    func_80036394(s->list, &r, &D_800D71A4, 0);
    func_80036394(s->list, &r, &D_800D71A4, 0);
    lowered(2, "tournament", s->w * 30 / 640, s->h * 67 / 480, &D_800D7198, 0x11);
    for (p = 0; p < players; p++) lowered(1, func_8001E2B4(p), ACROSS(p), s->h * 98 / 480, &D_800D7198, 0x14);
    for (n = 0; n < HUNT->many; n++) {
        const Col *c = (t = HUNT->turns[n]) == P_TRACK ? &D_800D7198 : &D_800D719C;
        lowered(1, t == TRACKS ? (const u8 *)NINTH_NAME : func_80034044(D_8005AF94[t]), s->w * 30 / 640, y, c, 0x11);
        for (p = 0; p < players; p++) if (HUNT->laps3[p][t]) {
            sum[p] += HUNT->laps3[p][t];
            func_800CC958(HUNT->laps3[p][t], D_80054B6C);
            lowered(1, D_80054B6C, ACROSS(p), y, c, 0x14);
        }
        y += s->h * 28 / 480;
    }
    y += s->h * 14 / 480;
    lowered(1, cup_next() >= 0 ? "total so far" : "tournament time", s->w * 30 / 640, y, &D_800D7198, 0x11);
    for (p = 0; p < players; p++) {          /* with two the one ahead is the bright one */
        func_800CC958(sum[p], D_80054B6C);
        lowered(1, D_80054B6C, ACROSS(p), y, sum[p] > sum[players - 1 - p] ? &D_800D719C : &D_800D7198, 0x14);
    }
    func_8001C434(0);
}
/* in the place of 800AA6AC, which links the pages after the finish: the laps, then ours, then what to do. The table of a race's whole times goes: here only the best lap counts */
void cup_results(void) {
    Page *last = &D_800DEF34;
    s32 p, k, time, more = cup_next() + 1;
    func_800AA6AC();
    if (!HUNT->on || !CUP) return;
    for (p = 0; p < 2; p++) {
        u16 *best = &HUNT->laps3[p][P_TRACK];
        for (*best = 0, k = 1; p < D_80050584.players && k <= CUP_LAPS; k++) {
            time = func_800E8CB0(p, k);
            if (time > 0xFFFF) time = 0xFFFF;
            if (time > 0 && (!*best || time < *best)) *best = time;
        }
    }
    if (last->it[0].next == (s32)&D_800DF104) last = &D_800DF104;
    last->it[0].next = (s32)&D_800E04F4; D_800E04F4.back = last;
    func_800470E4(&D_800E04F4, 0, 0, cup_draw, 0);
    D_800E04F4.it[0].next = (s32)&D_800E0894;
    func_800AA440(more != 0, &D_800E04F4);
    if (more) D_800E0894.it[0].id = 0x95;    /* the championship's "next race" */
    for (last = &D_800E0894; ; last = &D_800E0A64) {      /* what to do, and the page that asks if he is sure: "start again" is the tournament's */
        for (k = 0; k < last->n; k++) { Item *i = &last->it[k]; if (i->tag == 1000) i->id = 0x2B; if (i->action == func_800B334C) i->action = cup_again; }
        if (last == &D_800E0A64) break;
    }
}

/* in the place of 8001CA90 (which program runs next) where a race ends (GAME/8006CFCC): the menus are asked for, and if the next race is wanted it is another race instead. The game then
 * does what it does between two races of the arcade championship. On the game's own stack */
void after_race(s32 program) {
    Hunt *h = HUNT;
    if (!h->on && !h->watch) { D_80049258 = program; return; }
    shelf_wait();
    if (CUP && !h->next && !D_800D6BC1 && cup_next() >= 0) {      /* he goes on */
        if (h->ahead) { be(h->then); h->any = 1; h->next = 2; } else { cup_track(cup_next()); h->next = 1; }
        h->ahead = 0;
    }
    if (h->next) {
        s32 here = h->next == 2 && S->want && S->have == S->want;
        h->next = h->flying = 0;
        D_800504C0 = (D_800504C0 & 0x3FFFFFFF) | h->track / 3 << 30;
        func_80020EF8(h->track % 3);
        func_8001CFF4(0, h->car);
        if (CUP & 2 && TWO_PLAY) func_8001CFF4(1, h->rides[1][cup_place(h->track)]);
        func_800217F8();                     /* what the menus do last: what is raced, and nobody has beaten anything yet */
        func_80021190();                     /* a car without the race before on it, */
        func_80019B00(&D_800E9358[0], 0, 2 * sizeof D_800E9358[0]);      /* nor its last lap in the box: only the reading of the race's program emptied it */
        room9(h->track == TRACKS);
        shelf_quiet(here);
        return;
    }
    D_80049258 = program;
}

/* The game marks both drivers' files as a race is loaded, and opening one stops the race for more than a picture. saver() (src/always.c) keeps them, while somebody drives, for a lap just done, which it knows by
 * `since`: on the run-up that is written at every step, and the second one's file was saved with the race on (31/12: 5 pictures lost of 13,692 in two, none alone). So on the run-up the marks are put aside, and
 * given back a picture after the last one has crossed the line, when saver() has seen that lap begin, or as soon as nobody drives */
extern u8 D_8004E350[];
static u8 aside[4];
static void marks(s32 away) {
    s32 i;
    for (i = 0; i < 4; i++) {
        if (away) { aside[i] |= D_8004E350[i]; D_8004E350[i] = 0; }
        else { D_8004E350[i] |= aside[i]; aside[i] = 0; }
    }
}

/* in the place of 80099EFC, the last thing the loading does (GAME/800CED10): it stops every fade and takes the black away, and with two one whole picture of the road came out before ours began */
void func_80099EFC(void);
void still_black(void) {
    func_80099EFC();
    if (S->magic == S_MAGIC && S->quiet == 2) D_800DB708[0] = D_800DB708[1] = 0x10000;
}

/* The clock on the screen and the one of the finish count from the line, the first car's that passes it. The race's own
 * goes on as it was, from the go: the board of the start is taken away by it (GAME/8008E718). On the game's own stack */
s32 func_8006F8C4(void); s32 func_8006F90C(s32 car);
extern s32 D_800DA3E4[];                     /* each car's time at the finish */
static s32 line_since(void) {                /* -1: nobody has passed it */
    s32 p, at = -1;
    if (HUNT->began) return HUNT->began;
    for (p = 0; p < 2; p++) if (HUNT->flying >> p & 1 && (at < 0 || D_800E9688[p][0][0] < at)) at = D_800E9688[p][0][0];
    return at;
}
/* Two race without a last lap. The game's tables of a race have twelve laps: the times at every checkpoint, a car's laps, who came through and how many. Before
 * they are full the laps nobody needs any more go, the cars' own numbers with them, and HUNT->gone says how many (src/corner.c). Together, as far as the one behind allows; if he is very far behind the first goes on alone, and only
 * the gap between the two is wrong until he is near again */
#define FULL_AT 9
#define CAME ((u8 *)0x800E9050 + 6)          /* [12 laps][9]: how many came through */
#define ORDER ((s8 *)0x800E9050 + 0x72)      /* [12 laps][9][6]: who */
static void drop(void *table, s32 lap, s32 by, s32 with) {      /* a byte at a time: two of the tables lie at no whole word */
    s8 *to = table;
    s32 i;
    for (i = 0; i < 12 * lap; i++) to[i] = i < (12 - by) * lap ? to[i + by * lap] : with;
}
static void endless_laps(void) {
    s32 p, by, a = D_800E2480[0].lap, b = D_800E2480[1].lap, low = a < b ? a : b;
    if ((a > b ? a : b) < FULL_AT) return;
    if (!HUNT->began) HUNT->began = line_since();
    by = low > 1 ? low - 1 : 1;
    for (p = 0; p < 2; p++) {
        s16 *car = &D_800E2480[p].f0;        /* + 1 its lap, + 2 the last checkpoint's, + 4 the next one's */
        if (car[1] <= by) continue;
        car[1] -= by; car[2] -= by; car[4] -= by;
        drop(D_800E9688[p], sizeof D_800E9688[0][0], by, 0);
        drop((u8 *)&D_800E9358[p] + 0x4C, 4, by, 0);
        HUNT->gone[p] += by;
    }
    drop(CAME, 9, by, 0); drop(ORDER, 9 * 6, by, -1);
}
s32 line_clock(void) { s32 at; return !HUNT->on || !TWO_PLAY ? D_800DA3DC : (at = line_since()) < 0 ? 0 : D_800DA3DC - at; }
s32 line_finish(s32 car) {
    s32 t = car == -1 ? -1 : D_800DA3E4[car], at;
    return t > 0 && HUNT->on && TWO_PLAY && (at = line_since()) > 0 ? t - at : t;
}
const Rect *func_800D080C(s32 p); void func_800B4824(s32 p, u8 *);
/* in the countdown of a tournament's race: which track, how many are left, his time so far */
static void cup_says(s32 p) {
    Screen *s = D_80049A00;
    const Rect *at = func_800D080C(p);        /* his part of the screen */
    s32 t, n, all = HUNT->many, sum = 0, x = at->x + (at->w >> 1), y = at->y + at->h * 3 / 10;      /* above the car, under the boxes */
    if (!CUP || D_800DA328[0][0] != 5 || func_80066734()) return;
    for (t = 0; t < P_TRACKS; t++) sum += HUNT->laps3[p][t];
    t = P_TRACK; n = cup_place(t) + 1;
    lowered(1, t == TRACKS ? (const u8 *)NINTH_NAME : func_80034044(D_8005AF94[t]), x, y, &D_800D7198, 0x12);
    func_800264A0(D_80054B6C, n == all ? "track %d of %d, the last" : "track %d of %d, %d to go", n, all, all - n);
    placed(0, D_80054B6C, x, y + s->h * 26 / 480, &D_800D7198, 0x12);
    func_800CC958(sum, D_80054B6C + 16);
    func_800264A0(D_80054B6C, "total %s", D_80054B6C + 16);
    placed(0, D_80054B6C, x, y + s->h * 46 / 480, &D_800D7198, 0x12);
}

/* Behind the pages after the finish the game plays the race again, and at its end fades out and begins anew; while it fades the pages hear no button. In the time trial, which the tournament alone is now, there may be
 * no recording to play (a long lap): it faded for ever, and «next race» was never heard. So it is played once, if it is there; then the car stands. In the place of 80099F80 in GAME/8006C990 */
void once_more(s32 p, s32 quick, void (*then)(void), s32 how, s32 a, s32 b) { if (!CUP || TWO_PLAY || how == 2) func_80099F80(p, quick, then, how, a, b); }

void race_says(s32 p, u8 *x) { func_800B4824(p, x); cup_says(p); }      /* in the place of what the game writes over a view: with two the box of times is not there */

/* The tournament alone is a time trial, and in there the game neither ends a race nor keeps more than one lap: GAME/800FCAA4 never writes which lap the last checkpoint was of, which is what the finish
 * (800CA30C) and the place of a lap's time (800E8664) are read from; every lap went over the one before, in place 0, and the race went on for ever (31/12). So each lap is put in its own place here, and
 * after the third the car is told it has finished, as the game tells it */
#define ALONE_LAPS ((s32 *)((u8 *)&D_800E9358[0] + 0x4C))
static void cup_alone(void) {
    s32 n = D_800E2480[0].lap, since = D_800E9358[0].since;
    if (since == HUNT->began) return;        /* it changes when a lap is counted */
    HUNT->began = since;
    if (n < 1 || n > CUP_LAPS) return;
    ALONE_LAPS[n] = ALONE_LAPS[0];
    if (n == CUP_LAPS) ((u8 *)&D_800E2480[0])[26] = 1;
}

static void hunt_tick(s32 race) {            /* once a picture, on our own stack */
    Hunt *h = HUNT;
    s32 p, players = TWO_PLAY ? 2 : 1;
    if (!race) return;
    marks(h->on && D_800DA328[0][0] == DRIVING && h->flying != (1 << players) - 1);
    if (S->magic == S_MAGIC && S->quiet == 2) {          /* from the black: asked again until the countdown is there, because the loading ends by stopping every fade */
        if (D_800DA328[0][0] == 5) S->quiet = 1;
        for (p = 0; p < players; p++) func_80099F80(p, QUICK, 0, 2, 0, 0);
    }
    if (D_800DA328[0][0] < 5 || D_800DA328[0][0] > DRIVING) { h->asking = 0; return; }
    if (D_800DA328[0][0] == 5) {             /* the countdown */
        h->flying = 0; h->began = 0; h->gone[0] = h->gone[1] = 0;
        if (h->endless && TWO_PLAY && !CUP) D_800E2480[0].last = D_800E2480[1].last = 1000;
        if (CUP && !TWO_PLAY) { D_800E2480[0].last = CUP_LAPS; ALONE_LAPS[1] = ALONE_LAPS[2] = ALONE_LAPS[3] = 0; }
        if (h->on && !h->ahead && D_800DA2AC < LAST_START) hunt_ahead();
    }
    if (func_80066734()) {
        if (!h->asking) ask_page();
        else if (h->asking < 200) h->asking++;
        return;
    }
    h->asking = 0;
    if (!h->on) return;                      /* a record looked at: only the page is ours */
    for (p = 0; p < players; p++) {          /* until the line, and at the step that crosses it */
        if (func_800CA078(p) < 0) h->flying &= ~(1 << p);
        if (h->flying >> p & 1) continue;
        D_800E9358[p].since = D_800DA3DC;
        if (!func_800212B0()) D_800E9688[p][0][0] = D_800DA3DC;      /* where a race of so many laps counts the first one from (GAME/800E8664) */
        if (func_800CA078(p) >= 0) h->flying |= 1 << p;
    }
    if (h->endless && TWO_PLAY && !CUP) endless_laps();
    if (CUP && !TWO_PLAY) cup_alone();
}
