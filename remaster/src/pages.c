/* pages.c — Arcade, Records (a new line): Drivers (records held, favourite car and track, laps), Cars (one car's best
 * lap on every track) and Maps (one track's best laps, car by car). */
#include "drivers.h"
#include "skins.h"
typedef struct { u8 *text; s16 id; u16 flags; s32 p[3]; } Line;
typedef struct Menu { u8 *text; s16 id; s8 lines, at; struct Menu *up; s32 pC; Line line[21]; } Menu;
extern Menu D_800A1B08;                      /* the Arcade menu */
extern u8 D_80091974[], D_80091978[], D_80091984[], D_80091988[], D_80091990[];    /* colours: bright, dim, bar, column titles */
extern u8 D_80085BC4[], D_80085CC8[];                /* open and move the strip of names at the bottom */
extern u8 D_800862C8[], D_800775F4[];                /* move the main strip; draw a plain list under Arcade */
extern const s32 D_8005B3D4[8];                      /* arcade track -> country */
void func_80046734(Menu *, const u8 *, s16, s32, Menu *, s32, u8, s32, s32);
void func_80046B24(Menu *, s32, s16, void *, s32);
void func_80046D4C(Menu *, const u8 *, s16, Menu *, s32, s32);
void func_800470E4(Menu *, void *, void *, void *, void *);
void func_800470FC(Menu *, s32);
void func_800897E0(void);                    /* the game's page of arcade lap records */
void func_800682A8(void); Menu *func_80089F24(void);
s32 func_8007FADC(Menu *, s32, s32, s32, s32, s32, s32);
s32 func_80067FD0(s32, s32, void *, s32, const u8 *);
void *func_80085354(void); void func_80066CE4(void *, s32); void func_80068620(const void *, s32);
u8 *func_8001BFD8(s32);
void func_80047304(s32);                     /* a menu sound */
void *func_80026D20(s32); s32 func_80027300(void *);         /* a piece of the working memory; given back */
void func_8003408C(void *, s32);             /* a job for when the menus close */
void func_80019B4C(void *to, const void *from, s32 size);
#define TOP 0x5A
#define STEP 0x19
#define ROWS 11

static s32 y, first, track_seen;
static s32 same_car(s32 a, s32 b) { return first_of(a) == first_of(b); }

/* the game draws every page as 640 x 480 */
static __attribute__((noinline)) s32 X(s32 n) { return D_80049A00->w * n / 640; }
static __attribute__((noinline)) s32 Y(s32 n) { return D_80049A00->h * n / 480; }

static void bar(s32 at, s32 high, void *colour, s32 see) {
    Rect r;
    r.x = X(30); r.y = at; r.w = D_80049A00->w - X(30) * 2; r.h = high;
    func_80036394(D_80049A00->list, &r, colour, see);
}
static void put(s32 font, const void *text, s32 x, void *colour) { func_80019DF0(font, text, X(x), y, colour, 0x12); }
static void number(s32 n, s32 x, void *colour) { func_800264A0(D_80054B6C, "%d", n); put(3, D_80054B6C, x, colour); }
static void title(s32 text, const void *own, s32 x) { put(0, text ? func_80034044(text) : own, x, D_80091990); }

static void top(Menu *m) {
    func_800682A8();
    func_80067FD0(func_8007FADC(m->up, X(24), Y(46) + 6, 0, 1, 0, -1), Y(46) + 6, D_80091974, 1, m->text);
    bar(Y(TOP) - Y(STEP), Y(STEP), D_80091984, 1);
    bar(Y(TOP), 2, D_80091978, 0);
    y = Y(TOP) + Y(19) - Y(STEP);
}
static void next_row(s32 i) {
    y = Y(TOP) + Y(19) + i * Y(STEP);
    bar(Y(TOP) + (i + 1) * Y(STEP), 2, D_80091978, 0);
}
static void tag(const u8 *name, s32 x) {
    u8 t[4];
    t[0] = name[0]; t[1] = name[1]; t[2] = name[2]; t[3] = 0;
    put(1, t, x, D_80091974);
}

static void day(s32 track, s32 car, s32 x) {
    s32 n = RECS->day[track][car];
    func_800264A0(D_80054B6C, n ? "%.2d.%.2d.%.2d" : "-", n & 31, n >> 5 & 15, n >> 9);
    put(n ? 3 : 1, D_80054B6C, x, n ? D_80091974 : D_80091978);
}

static void more(void) { first += ROWS; func_80047304(5); }

static void by_car(Menu *m) {
    CarRec *r = RECS->r[m->at];
    u8 order[CARS];
    u8 hint[96];
    s32 n = 0, i, k;
    rec_sync();
    for (i = 0; i < CARS; i++) {
        if (!r[i].time) continue;
        for (k = n++; k > 0 && r[order[k - 1]].time > r[i].time; k--) order[k] = order[k - 1];
        order[k] = i;
    }
    if (track_seen != m->at || first >= n) { first = 0; track_seen = m->at; }
    top(m);
    title(0, "Driver", 110); title(0x154, 0, 262); title(0x155, 0, 382); title(0x15D, 0, 460); title(0, "Date", 560);
    for (i = first; i < n && i < first + ROWS; i++) {
        CarRec *c = &r[order[i]];
        s32 t = c->time;
        next_row(i - first);
        number(i + 1, 44, D_80091978);
        tag(c->name, 110);
        put(1, func_8001BFD8(car_of(order[i])), 262, D_80091974);
        put(1, c->automatic ? "AT" : "MT", 382, D_80091974);
        func_800264A0(D_80054B6C, "%.2d:%.2d.%.2d", t / 6000, t / 100 % 60, t % 100);
        put(3, D_80054B6C, 460, D_80091974);
        day(m->at, order[i], 560);
    }
    if (!n) { next_row(0); put(1, func_80034044(0x15A), 320, D_80091974); }
    func_80066CE4(func_80085354(), 1);
    if (n > ROWS) func_800264A0(hint, "Left / Right: change map.   $ More cars (%d-%d of %d).   \xA3 Back.", first + 1, i, n);
    else func_800264A0(hint, "Left / Right: change map.   \xA3 Back.");
    func_80068620(hint, 1);
}

static u8 kind[ALL_CARS];                        /* line of the page Cars -> car, one a kind */

static void one_car(Menu *m) {
    s32 t;
    rec_sync();
    top(m);
    title(0, "Map", 110); title(0, "Driver", 220); title(0x155, 0, 325); title(0x15D, 0, 430); title(0, "Date", 545);
    for (t = 0; t < TRACKS; t++) {
        CarRec *c = rec_best(t, kind[m->at]);
        s32 v = c->time;
        next_row(t);
        put(1, func_80034044(D_8005B3D4[t] + 0x27), 110, D_80091978);
        if (!v) { put(1, "-", 220, D_80091978); put(1, "-", 325, D_80091978); put(1, "-", 430, D_80091978); put(1, "-", 545, D_80091978); continue; }
        tag(c->name, 220);
        put(1, c->automatic ? "AT" : "MT", 325, D_80091974);
        func_800264A0(D_80054B6C, "%.2d:%.2d.%.2d", v / 6000, v / 100 % 60, v % 100);
        put(3, D_80054B6C, 430, D_80091974);
        day(t, c - RECS->r[t], 545);
    }
    func_80066CE4(func_80085354(), 1);
    func_80068620("Left / Right: change car.   \xA3 Back.", 1);
}

static s32 most(u16 *n, s32 count) {
    s32 i, best = 0;
    for (i = 1; i < count; i++) if (n[i] > n[best]) best = i;
    return best;
}
static s32 favorite(u16 *laps) { return car_of(most(laps, CARS)); }

typedef struct { const u8 *name; s16 records; Laps *laps; } Driver;
static Driver d[DRIVERS];
static s32 known;

static Driver *who(const u8 *a) {
    s32 i;
    for (i = 0; i < known; i++) if (d[i].name[0] == a[0] && d[i].name[1] == a[1] && d[i].name[2] == a[2]) return &d[i];
    if (known == DRIVERS) return 0;
    d[known].name = a; d[known].records = 0; d[known].laps = 0;
    return &d[known++];
}

static void drivers(Menu *m) {
    Driver x, *p;
    s32 i, k, c, laps;
    known = 0;
    rec_sync();
    for (i = 0; i < TRACKS * CARS; i++) if (RECS->r[0][i].time && (p = who(RECS->r[0][i].name))) p->records++;
    for (i = 0; i < DRIVERS; i++) if (RECS->laps[i].name[0] && (p = who(RECS->laps[i].name))) p->laps = &RECS->laps[i];
    for (i = 1; i < known; i++) {
        x = d[i];
        for (k = i; k > 0 && d[k - 1].records < x.records; k--) d[k] = d[k - 1];
        d[k] = x;
    }
    top(m);
    title(0, "Driver", 110); title(0, "Records", 188); title(0, "Favorite Car", 308); title(0, "Favorite Map", 462); title(0, "Laps", 565);
    for (i = 0; i < known && i < ROWS; i++) {
        Laps *l = d[i].laps;
        next_row(i);
        number(i + 1, 44, D_80091978);
        tag(d[i].name, 110);
        number(d[i].records, 188, D_80091974);
        for (laps = c = 0; l && c < CARS; c++) laps += l->car[c];
        put(1, laps ? func_8001BFD8(favorite(l->car)) : (const u8 *)"-", 308, D_80091974);
        put(1, laps ? func_80034044(D_8005B3D4[most(l->track, TRACKS)] + 0x27) : (const u8 *)"-", 462, D_80091974);
        number(laps, 565, D_80091974);
    }
    if (!known) { next_row(0); put(1, func_80034044(0x15A), 320, D_80091974); }
    func_80068620("Records: best lap of a car on a map.   \xA3 Back.", 1);
}

#ifdef RECORD
#define ROOMS 9                              /* Records, its four, the drivers of a record, the tournament, the laps with two, its rules (src/pagine.c) */
#else
#define ROOMS 4
#endif
static u32 room[ROOMS][0x1D0 / 4];           /* our pages: Records and its three */
#define PAGE(n) ((Menu *)room[n])

static void page(s32 n, const u8 *name, void *draw, s32 strip) {
    func_800470E4(PAGE(n), strip ? D_80085BC4 : 0, strip ? D_80085CC8 : 0, draw, 0);
    func_800470FC(PAGE(n), 0);
    func_80046D4C(PAGE(0), name, -1, PAGE(n), 0, -1);
}

static void rec_back(void);
static void tidy(void);
static void books_open(void);
#ifdef RECORD
static s32 records_section(void);
#endif
/* in the place of the call that builds the arcade lap records page */
void pages(void) {
    static const u8 names[4][8] = { "Records", "Drivers", "Cars", "Maps" };
    s32 i, n;
    books_open();
    tidy();
    rec_back();
    func_800897E0();
#ifdef RECORD
    if (records_section()) return;
#endif
    for (i = 0; i < 4; i++) func_80046734(PAGE(i), names[i], -1, 0, i ? PAGE(0) : &D_800A1B08, 0, 1, 0, i == 0);
    func_80046B24(PAGE(1), 0, -1, 0, -1);
    for (i = n = 0; i < ALL_CARS; i++) {
        if (first_of(i) != i) continue;
        kind[n++] = i;
        func_80046B24(PAGE(2), 0, NAME_OF(i), 0, -1);
    }
    for (i = 0; i < TRACKS; i++) func_80046B24(PAGE(3), 0, D_8005B3D4[i] + 0x27, more, -1);
    page(1, names[1], drivers, 0);
    page(2, names[2], one_car, 1);
    page(3, names[3], by_car, 1);
    func_800470E4(PAGE(0), 0, D_800862C8, D_800775F4, 0);
    func_800470FC(PAGE(0), 0);
    func_80046D4C(&D_800A1B08, names[0], -1, PAGE(0), 0, -1);
}

#include "pilots.c"
#ifdef RECORD
#include "pagine.c"
#else
static void theirs_moved(void) { }
static void theirs_on(void) { }
static s32 moment_woke(void) { return 0; }
#endif
#include "cars.c"

/* ---- a ninth arcade track: the game is made for 3 groups of 3 races and uses 8. A ninth line in the two
 * lists of tracks (single race, time trial): line 8 = group 2, race 2 = the file CHA09 (GAME/800CE218). Only on a disc built with a ninth track (tools/disco.py). */
extern Menu D_800A3638, D_800A3808, D_800A2248, D_800A3298;
extern u8 D_8008B07C[], D_8008B054[], D_800749EC[], D_80054B6C[];
void func_8007F9C8(void); void func_8008A464(Menu *); Strip *func_80085384(void); void func_80073BB0(Menu *);
u8 func_8001CAE0(void); void func_80060FF4(s32 mode);
#define NINTH 0x47                           /* a line of text the game never shows ("Temp Colour 1"): the disc builder writes the track's name there */
static void open9(Menu *m) {                 /* the game's own opening lights 8 lines and measures 8 names */
    Strip *s;
#ifdef RECORD
    if (m == &D_800A3638 && (func_8001CAE0() & 0xFF) == 6) {      /* a race of two: nobody asks how hard any more, so the tracks are the ones the time trial has, not three */
        s32 i;
        func_80060FF4(7); func_8008A464(m); func_80060FF4(6);
        for (i = 0; i < 8; i++) m->line[i].flags = (m->line[i].flags & ~1) | (D_800A3808.line[i].flags & 1);
    } else
#endif
    func_8008A464(m);
    if (m->lines != 8) return;               /* the first difficulty lists three */
    s = func_80085384();
    m->lines = s->n = 9; m->line[8].flags |= 1;
    func_800342C0(D_80054B6C, func_80034044(NINTH)); func_800262DC(D_80054B6C);
    s->wide[8] = func_80019CAC(2, D_80054B6C);
}
/* Drawing memory, on the ninth alone. The game gives the roadside
 * things half of what is free after sky and cars, then leaves out all the others; the ground after them gets 3/4 of the rest. There the things may take all but THINGS_KEEP bytes,
 * the ground all but GROUND_KEEP of the rest, and a near triangle that does not bend to the eye is not cut up (src/near.c). Eight words of the game: put when the ninth is chosen, given back when the menus
 * open or another track is chosen. */
#include "nona.h"
#ifdef RECORD
static void single(Menu *m);                 /* src/caccia.c */
#else
static void single(Menu *m) { }
void order(void) { func_8007F9C8(); }
#endif
static void pick9(Menu *m) { room9(1); single(m); ((void (*)(Menu *))D_8008B07C)(m); }
static void pick8(Menu *m) { room9(0); single(m); ((void (*)(Menu *))D_8008B07C)(m); }
#ifdef RECORD
/* Up and down turn the track round, as they change a car's colour.
 * Every opening of the main menu puts it back (src/caccia.c main_back) */
static void track_step(Menu *m) {
    ((void (*)(Menu *))D_8008B054)(m);
    if (theirs && D_8004BC84 & 0x50) { HUNT->back ^= 1; func_80047304(5); }
}
/* the facts of a track backwards: the game writes its own two records and the drivers' bests, so for that moment they are ours */
extern u8 D_8005B134[];                      /* "%.2d:%.2d.%.2d" */
static void info_back(Menu *m, void (*draw)(Menu *)) {
    static const u8 as[15] = "%.2d:%.2d.%.2d";
    GameRec *g = &func_8001CB90()->lap[m->at], was = *g;
    OwnRec own[2];
    Best b, best = { 0 };
    s32 i, k, t, n = func_8001CAC8();
    for (k = 0; k < P_REAL; k++) if (prim_car(m->at, k | P_BACK, &b) && (!best.time || b.time < best.time)) best = b;
    g->time = best.time ? best.time : NO_TIME;
    for (i = 0; i < 4; i++) g->name[i] = best.name[i];
    for (i = 0; i < n && i < 2; i++) {
        OwnRec *o = &func_8001EF68(i)->lap[m->at];
        own[i] = *o; o->set = 0;
        for (k = 0; k < P_REAL; k++) if ((t = prim_personal(func_8001E2B4(i), m->at, k | P_BACK)) && (!o->set || t < o->time)) { o->set = 1; o->time = t; }
    }
    if (!best.time) for (i = 0; i < 9; i++) D_8005B134[i] = "--:--.--"[i];      /* the game would write 4:00.00: these are the letters it writes a time with */
    draw(m);
    for (i = 0; i < 15; i++) D_8005B134[i] = as[i];
    *g = was;
    for (i = 0; i < n && i < 2; i++) func_8001EF68(i)->lap[m->at] = own[i];
    func_80019DF0(2, "backwards", X(415), Y(250), D_80091974, 0x21);
}
void track_hint(const void *text, s32 one) {      /* in the place of the game's last line of that page */
    if (theirs) { func_800264A0(D_80054B6C, "Left / Right: track.   Up / Down: %s.   $ Drive it.   \xA3 Back.", HUNT->back ? "as it is" : "drive it backwards"); text = D_80054B6C; }
    func_80068620(text, one);
}
#else
#define track_hint func_80068620
#endif
static void tracks9(Menu *m, Menu *up, void *draw) {
    s32 i;
    func_80046734(m, 0, 0x25, 0, up, 0, 1, 0, 0);
    for (i = 0; i < 8; i++) func_80046B24(m, 0, 0xE3 + i, (u8 *)pick8, -1);
    func_80046B24(m, 0, NINTH, (u8 *)pick9, -1);
#ifdef RECORD
    func_800470E4(m, open9, track_step, draw, 0);
#else
    func_800470E4(m, open9, D_8008B054, draw, 0);
#endif
    func_800470FC(m, 0);
}
void tracks_race(void) { room9(0); tracks9(&D_800A3638, &D_800A2248, D_800749EC); }      /* in the place of 8008BD6C */
void tracks_trial(void) { tracks9(&D_800A3808, &D_800A3298, D_800749EC); }     /* in the place of 8008BED0 */
/* The facts of the track under the cursor (80073BB0): its tables have 8 rows, followed at once by the rally's. The ninth is drawn here, the same
 * lines in the same places: the country's picture (the first track's), its own map, place, length, surfaces, record and each driver's best. */
#ifndef NINTH_PLACE
#define NINTH_PLACE ""
#define NINTH_KM 0
#define NINTH_HM 0
#define NINTH_SURF { 0, 100 }, { 0, 0 }
#endif
typedef struct { u8 p[0x1C]; Rect r; } Pic;
extern Pic *D_8009AB6C[]; extern const s32 D_8005B310[8]; extern Rect D_8009AA90;
extern u8 D_8005B298[], D_8005B2AC[], D_8005B2B8[], D_8005B2BC[], D_8005B2C4[];     /* "%s: %s", "%s: %d.%d", "km", "%s: ", "%d%% %s" */
void func_800363B4(Pic *, Rect *, Rect *, void *, s32, s32); void func_8006ACC0(s32, s32); void func_80020E1C(void);
u8 func_8001CAC8(void); u8 func_8001E3D4(u8); void func_80039EC0(u8 *, const u8 *);
u8 ninth_map[324] = { 1 };                   /* 36 x 36 dots, 2 bits each: the disc builder draws the road in it and points the game's table of maps here */
static void fact(s32 x, s32 at) { column(1, D_80054B6C, x, at, D_80091978, 0x21); }
static void lap_time(u32 t, s32 at) {
    func_800264A0(D_80054B6C, "%.2d:%.2d.%.2d", t / 6000, t / 100 % 60, t % 100);
    fact(X(415) + X(58), at);
}
static void info(Menu *m) {
    static const u8 surf[2][2] = { NINTH_SURF };              /* which (0 tarmac, 1 gravel...), percent */
    Pic *p = D_8009AB6C[D_8005B310[0]];
    GameRec *g = &func_8001CB90()->lap[8];
    s32 x = X(415), at = Y(75) + Y(80), low = Y(75) + Y(8) * 36, i, n = 0;
    if (m->at != 8) { func_80073BB0(m); return; }
    func_80020E1C();
    D_8009AA90.x = x; D_8009AA90.y = Y(75); D_8009AA90.w = p->r.w; D_8009AA90.h = p->r.h;
    func_800363B4(p, &p->r, &D_8009AA90, D_80091974, 0, 0);
    func_8006ACC0(8, 1);
    func_800264A0(D_80054B6C, D_8005B298, func_80034044(0x174), NINTH_PLACE); fact(x, at); at += Y(16);
    func_800264A0(D_80054B6C, D_8005B2AC, func_80034044(0x175), NINTH_KM, NINTH_HM); func_80039EC0(D_80054B6C, D_8005B2B8); fact(x, at); at += Y(16);
    func_800264A0(D_80054B6C, D_8005B2BC, func_80034044(0x176)); fact(x, at); at += Y(16);
    for (i = 0; i < 2 && surf[i][1]; i++, at += Y(16)) { func_800264A0(D_80054B6C, D_8005B2C4, surf[i][1], func_80034044(0x177 + surf[i][0])); fact(x, at); }
    if (g->time < NO_TIME) lap_time(g->time, low);
    else column(1, "--:--.--", X(415) + X(58), low, D_80091978, 0x21);
    func_800264A0(D_80054B6C, "%s", g->name); fact(x, low);
    column(1, func_80034044(0x17C), x, low - Y(16), D_80091978, 0x21);
    for (i = 0; i < func_8001CAC8(); i++) {
        OwnRec *o = &func_8001EF68(i)->lap[8];
        if (func_8001E3D4(i)) continue;
        n++;
        if (o->set) lap_time(o->time, low - (n + 2) * Y(16));
        else column(1, "--:--.--", X(415) + X(58), low - (n + 2) * Y(16), D_80091978, 0x21);
        func_800264A0(D_80054B6C, "%s", func_8001E2B4(i)); fact(x, low - (n + 2) * Y(16));
    }
    if (n) column(1, func_80034044(0x17D), x, low - (n + 3) * Y(16), D_80091978, 0x21);
    track_hint(func_80034044(0xE2), 1);
}
#ifdef RECORD
void track_info(Menu *m) { if (theirs && HUNT->back) info_back(m, info); else info(m); }
#else
void track_info(Menu *m) { info(m); }
#endif
#ifdef RECORD
#include "caccia.c"
#endif
#include "sfondo.c"
