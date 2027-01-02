/* pagine.c — part of pages.c, only with --record: Records in the main menu, in the place of Drivers. A list of four pages: the drivers, the cars,
 * the maps, the leaderboard of the cars. With 2 MB nothing of it is built and the menus are those of before.
 * A driver's numbers are in his own file, which the game reads only for who races: here all of them are read, one after the other, while the menu goes on. */
#include "primati.h"
#define RECORDS_LINE 0x48                    /* a line of text the game never shows: tools/disco.py writes "records" there */
#define NINTH_LINE 0x47                      /* NINTH in src/pages.c */
#define PILOTS 14                            /* files of drivers a card can hold */
#define MAIN ((Menu *)D_8009B75C)

Pilot pilot_rows[PILOTS];                    /* in the order of the page */

typedef struct { u16 time; u8 place, name[4]; } Held;     /* a car's record on a track, whoever drove it. time 0 = none; place: 1 = no car is faster there, the same time = the same place */
#define BESTS 0x807D4250                     /* after the second lap of src/fantasma.h, before src/sessanta.c's tables: in the menus' file its zeroes took the room of code. rank() writes all of it */
#define bests ((Held (*)[P_CARS])BESTS)       /* by real car */
_Static_assert(BESTS + P_TRACKS * P_CARS * sizeof(Held) <= 0x807D5000, "src/sessanta.c's tables");
static s32 kinds;                            /* how many real cars: kind[] in src/pages.c, in the game's order */
/* a line of the three pages of cars: all they show is here. place 0 = none. The leaderboard: `sum` of the places on `maps` tracks, `firsts` of them first places */
typedef struct { u8 page, place, car, track; u16 time, sum; u8 name[4], maps, firsts, pad[2]; } CarRow;
CarRow car_rows[ALL_CARS];

/* ---- the drivers' files ---- */
static Block *theirs;                        /* one a driver, in the order of the card */
static u8 got[PILOTS];                       /* 0 to read, 1 here, 2 cannot be read */
static s8 reading_of = -1;

static s32 theirs_gone(void) {
    prim_ask_end();
    func_80027300(theirs);
    theirs = 0; reading_of = -1;
    return 1;
}

static void count(Pilot *p) {                /* laps, favourites, time: from his file, and from the old count of laps */
    const u8 *key = D_8004FC94[0][p->who].name;
    const Block *b = got[p->who] == 1 && theirs[p->who].magic == P_MAGIC ? &theirs[p->who] : 0;
    s32 i, n, best = 0;
    p->read = got[p->who];
    p->played = b ? b->played : 0;
    p->laps = 0; p->car = p->track = -1;
    for (i = 0; i < P_CARS; i++) {
        n = prim_block_laps(b, key, -1, i);
        p->laps += n;
        if (n > best) { best = n; p->car = i; }
    }
    for (i = best = 0; i < P_TRACKS; i++) if ((n = prim_block_laps(b, key, i, -1)) > best) { best = n; p->track = i; }
    if (p->car >= 0) for (i = 0; i < ALL_CARS; i++) if (P_CAR(i) == p->car) { p->car = i; break; }
}

static void cars_rank(void) {
    s32 t, k, i;
    for (t = 0; t < P_TRACKS; t++) for (k = 0; k < P_CARS; k++) {
        Held *h = &bests[t][k];
        for (i = h->place = 0; i < P_CARS; i++) if (h->time && bests[t][i].time && (i == k || bests[t][i].time < h->time)) h->place++;
    }
}

#define LOOKS_BACK (HUNT->back ? P_BACK : 0)
static void rank(void) {                     /* who holds what now; the most records first; as many: who has driven more laps; else as on the card */
    Pilot x;
    Best b;
    s32 i, k, t;
    s32 way = LOOKS_BACK;
    for (i = 0; i < people; i++) pilot_rows[i].records = 0;
    for (t = 0; t < P_TRACKS; t++) for (k = 0; k < P_CARS; k++) {
        bests[t][k].time = prim_car(t, k, &b);
        if (!b.time) continue;
        for (i = 0; i < 4; i++) bests[t][k].name[i] = b.name[i];
        for (i = 0; i < people; i++) if (key_same(D_8004FC94[0][pilot_rows[i].who].name, b.name)) { pilot_rows[i].records++; break; }
    }
    if (way) for (t = 0; t < P_TRACKS; t++) for (k = 0; k < P_CARS; k++) {      /* the page looked at is about the tracks backwards; who holds how many is always of the tracks as they are */
        bests[t][k].time = prim_car(t, k | way, &b);
        for (i = 0; i < 4; i++) bests[t][k].name[i] = b.name[i];
    }
    for (i = 1; i < people; i++) {
        x = pilot_rows[i];
        for (k = i; k > 0; k--) {
            Pilot *a = &pilot_rows[k - 1];
            if (a->records > x.records || (a->records == x.records && (a->laps > x.laps || (a->laps == x.laps && a->who < x.who)))) break;
            pilot_rows[k] = *a;
        }
        pilot_rows[k] = x;
    }
    cars_rank();
}

static void theirs_again(void) {             /* what each driver holds now; the files are read once, in the background, from the first picture of the menus (books_on) */
    s32 i, k;
    Prim *m = PRIM;
    if (!theirs) return;
    rec_sync();
    for (i = 0; i < people; i++) {           /* who has raced since the game was switched on is in memory, newer than his file */
        for (k = 0; k < MET; k++) if (m->state[k] == 1 && key_same(m->d[k].key, D_8004FC94[0][i].name)) { func_80019B4C(&theirs[i], &m->d[k], sizeof(Block)); got[i] = 1; }
        pilot_rows[i].who = i; count(&pilot_rows[i]);
    }
    rank();
}
static s32 moment_woke(void) { s32 is = theirs && HUNT->moved; if (is) HUNT->moved = 0; return is; }
static void theirs_moved(void) {
    s32 i;
    for (i = 0; i < PILOTS; i++) got[i] = 0;
    theirs_again();
}

static void theirs_on(void) {                /* at every picture */
    s32 i, k;
    if (!theirs) return;
    if (reading_of >= 0) {
        if (ASK->state == ASKED) return;
        if (reading_of < people && key_same(ASK->key, D_8004FC94[0][reading_of].name)) {      /* a new driver may have moved the others */
            got[reading_of] = ASK->state == GIVEN ? 1 : 2;
            if (ASK->state == GIVEN) prim_lend(&theirs[reading_of]);
            for (i = 0; i < people; i++) if (pilot_rows[i].who == reading_of) { count(&pilot_rows[i]); break; }
            rank();
        }
        reading_of = -1;
    }
    for (i = 0; i < people && got[i]; i++) ;
    if (i >= people) return;
    file_name(ASK->file, &D_8004FC94[0][i]);
    for (k = 0; k < 4; k++) ASK->key[k] = D_8004FC94[0][i].name[k];
    ASK->to = &theirs[i];
    reading_of = i;
    ASK->state = ASKED;
}

/* ---- the pages ---- */
static void section_open(Menu *m, u8 back) { if (back && !HUNT->back) return; HUNT->back = 0; theirs_again(); }
static void section_step(Menu *m) { ((void (*)(Menu *))D_800862C8)(m); theirs_on(); }
static void section_draw(Menu *m) {
    func_800682A8();
    func_80067FD0(X(24), Y(46) + 6, D_80091974, 1, m->text);
    func_800676D0(m, 0, -1, -1, 0, 1);
    func_8006882C(MAIN, 0, 0);
}

static const u8 *map_name(s32 t) {
    static u8 own[24];                       /* the ninth's is written small, for the strip: here a capital, as the others */
    if (t < TRACKS) return func_80034044(D_8005B3D4[t] + 0x27);
    func_800342C0(own, func_80034044(NINTH_LINE));
    if (own[0] >= 'a' && own[0] <= 'z') own[0] -= 32;
    return own;
}
static Pilot *pilot_at(s32 at) {             /* the driver at that place on the card; 0 = this console has 2 MB */
    Pilot *p = pilot_rows;
    if (!theirs) return 0;
    while (p->who != at && p < pilot_rows + PILOTS - 1) p++;
    return p;
}
static void pilots_open(Menu *m, u8 back) {
    if (back) theirs_again();                /* from the old page of the drivers: somebody may be new */
    m->lines = people > ROWS ? 2 : 1;        /* a line of the menu = eleven drivers: left and right turn the page */
    if (m->at >= m->lines) m->at = 0;
}
static void pilots_step(Menu *m) { theirs_on(); }
static void pilots_old(Menu *m) { func_80047234(&D_8009B92C); }
static void pilots_draw(Menu *m) {
    s32 i, from = m->at * ROWS;
    u8 hint[96];
    top(m);
    title(0, "Driver", 112); title(0, "Records", 196); title(0, "Laps", 243); title(0, "Time Played", 303); title(0, "Favorite Car", 415); title(0, "Favorite Map", 549);
    for (i = from; i < people && i < from + ROWS; i++) {
        Pilot *p = &pilot_rows[i];
        u32 s = p->played / 100;
        next_row(i - from);
        number(i + 1, 41, D_80091978);
        put(1, row_name(p->who), 112, D_80091974);
        number(p->records, 196, D_80091974);
        number(p->laps, 243, D_80091974);
        func_800264A0(D_80054B6C, s ? "%d:%.2d:%.2d" : p->read ? "--" : "...", s / 3600, s / 60 % 60, s % 60);
        put(s ? 3 : 1, D_80054B6C, 303, D_80091974);
        put(1, p->car < 0 ? (const u8 *)"--" : func_8001BFD8(p->car), 415, D_80091974);
        put(1, p->track < 0 ? (const u8 *)"--" : map_name(p->track), 549, D_80091974);
    }
    if (!people) { next_row(0); put(1, func_80034044(0x15A), 320, D_80091974); }
    func_800264A0(hint, "%s$ Manage drivers.   \xA3 Back.", people > ROWS ? "Left / Right: more drivers.   " : "");
    func_80068620(hint, 1);
}

/* ---- the pages of the cars ---- */
static const u8 none[] = "--";
static void place(s32 n, s32 x, void *colour) { if (n) number(n, x, colour); else put(1, none, x, colour); }
static void clock_at(s32 time, s32 x) {
    func_800264A0(D_80054B6C, time ? "%.2d:%.2d.%.2d" : (const char *)none, time / 6000, time / 100 % 60, time % 100);
    put(time ? 3 : 1, D_80054B6C, x, D_80091974);
}
static void record(const CarRow *r, s32 time_at, s32 name_at) {        /* the time, and who holds it: his whole name if the card has it */
    Name *n = name_find(r->name);
    clock_at(r->time, time_at);
    put(1, !r->time ? none : n ? n->name : r->name, name_at, D_80091974);
}
static CarRow row_of(s32 page, s32 t, s32 car) {
    Held *h = &bests[t][P_CAR(car)];
    return (CarRow){ page, h->place, car, t, h->time, 0, { h->name[0], h->name[1], h->name[2] } };
}

/* The lit line of the pages Cars and Maps: up and down move it, and it says whether the card has the lap of that record. Another lap is never shown in its place */
extern u32 D_8004BC84;                       /* the buttons just pressed, one picture long */
static s32 chosen, seek;                     /* the lit line; seek: back from a race, the line of this real car + 1 is to be found; the line is kept */
static u8 keep;
static void strip_open(Menu *m, u8 back) {
    ((void (*)(Menu *, s32))D_80085BC4)(m, back);
    if (keep) theirs_again(); else first = chosen = 0;
    keep = 0;
}
static void lit_in(void) {
    if (chosen < first) first = chosen;
    if (chosen >= first + ROWS) first = chosen - ROWS + 1;
}
static void lit_bar(s32 i) { bar(Y(TOP) + i * Y(STEP) + 2, Y(STEP) - 2, D_80091984, 1); }
static s32 lit_lap(void) {                   /* 1 = the record's own lap is on the card; 0 = it is not; -1 = still being read */
    const CarRow *r = &car_rows[chosen];
    s32 t = r->time ? ghost_kept(r->track, P_CAR(r->car) | LOOKS_BACK) : 0;
    return t < 0 ? t : t && t == r->time;
}
static s32 folk_find(s32 t, s32 car);
static const char *lit_says(void) { s32 is; if (folk_find(car_rows[chosen].track, car_rows[chosen].car) > 1) return "$ All drivers."; is = lit_lap(); return is < 0 ? "..." : is ? "$ Watch the lap." : car_rows[chosen].time ? "No lap saved." : "No record."; }
/* CLAUDIO's times: the laps that are on the disc, tools/tutti.py; square looks at them */
static const struct { u8 track, car; u16 time; } his[] = { HIS_TIMES };
static s32 his_time(const CarRow *r) { s32 i; for (i = 0; !HUNT->back && i < (s32)(sizeof(his) / sizeof(his[0])); i++) if (his[i].track == r->track && his[i].car == P_CAR(r->car)) return his[i].time; return 0; }
static void show_lap(Menu *m, s32 track, s32 car, s32 how); static void folk_go(Menu *m, s32 track, s32 car);      /* src/caccia.c */
static const char *his_says(void) { return his_time(&car_rows[chosen]) ? "Square: Claudio.  " : ""; }
static void strip_step(Menu *m) {
    s32 rows = m == PAGE(3) ? kinds : P_TRACKS, by = D_8004BC84 & 0x10 ? rows - 1 : D_8004BC84 & 0x40 ? 1 : 0;
    ((void (*)(Menu *))D_80085CC8)(m); theirs_on();
    if (D_8004BC84 & 0x2000) { HUNT->back ^= 1; rank(); func_80047304(5); return; }      /* the same page of the tracks backwards */
    if (D_8004BC84 & 0x8000) { if (his_time(&car_rows[chosen])) show_lap(m, car_rows[chosen].track, car_rows[chosen].car, CLAUDIOS); else func_80047304(4); return; }
    if (!by) return;
    chosen = (chosen + by) % rows; func_80047304(5);
    lit_in();
}
static void watch_go(Menu *m);               /* src/caccia.c */

#define WAY_OTHER (HUNT->back ? "normal" : "backwards")
static void way_says(void) { if (HUNT->back) func_80019DF0(1, "Backwards", X(440), Y(46) + 6, D_80091974, 0x14); }
static void car_draw(Menu *m) {              /* one car on the nine tracks */
    s32 t;
    top(m);
    title(0, "Map", 100); title(0, "Record", 225); title(0, "Driver", 340); title(0, "Claudio", 455); title(0, "Place", 570);
    for (t = 0; t < P_TRACKS; t++) {
        car_rows[t] = row_of(2, t, kind[m->at]);
        next_row(t);
        if (t == chosen) lit_bar(t);
        put(1, map_name(t), 100, D_80091978);
        record(&car_rows[t], 225, 340);
        clock_at(his_time(&car_rows[t]), 455);
        place(car_rows[t].place, 570, D_80091974);
    }
    func_80066CE4(func_80085354(), 1);
    way_says();
    func_800264A0(D_80054B6C, "Left / Right: car.  Circle: %s.  %s  %s\xA3 Back.", WAY_OTHER, lit_says(), his_says());
    func_80068620(D_80054B6C, 1);
}

/* Every driver's best lap: cross on a record that more than one driver has a time for opens this page; the times are in their files, the laps on the second
 * card. The record's own lap is the first card's. A lap is there only if it is the one of that very time */
typedef struct { u16 time; u8 key[4]; } Folk;
static Folk folk[PILOTS + 2];                /* the fastest first; time 0 = the end */
static s32 folk_track, folk_car, folk_at;    /* what the page is about; the lit line */
static u8 folk_seek, folk_key[4];            /* back from a lap: its line is to be found; the lit driver: the others' files come in one by one, and he goes down */
static s32 folk_find(s32 t, s32 car) {       /* -> how many */
    Held *h = &bests[t][car = P_CAR(car)];
    s32 i, k, n = 0, holder = !h->time;
    for (i = 0; i <= people; i++) {
        Folk x = { 0 };
        const u8 *key = i < people ? D_8004FC94[0][i].name : h->name;
        if (i < people) { if (got[i] == 1 && theirs[i].magic == P_MAGIC) x.time = HUNT->back ? BACKS(&theirs[i], t)[car] & 0x7FFF : theirs[i].p[t][car].time; }
        else if (!holder) x.time = h->time;      /* he is not on the card any more, or his file is not read yet */
        if (!x.time) continue;
        if (key_same(key, h->name)) { if (holder) continue; holder = 1; if (h->time < x.time) x.time = h->time; }
        for (k = 0; k < 3; k++) x.key[k] = key[k];
        for (k = n++; k > 0 && folk[k - 1].time > x.time; k--) folk[k] = folk[k - 1];
        folk[k] = x;
    }
    folk[n].time = 0;
    return n;
}
static s32 folk_record(void) { Held *h = &bests[folk_track][P_CAR(folk_car)]; return folk[folk_at].time == h->time && key_same(folk[folk_at].key, h->name); }
static s32 folk_lap(void) {                  /* as lit_lap() */
    s32 t = folk_record() ? ghost_kept(folk_track, P_CAR(folk_car) | LOOKS_BACK) : ghost_his(folk_track, P_CAR(folk_car) | LOOKS_BACK, folk[folk_at].key);
    return t < 0 ? t : t && t == folk[folk_at].time;
}
static void folk_open(Menu *m, u8 back) { keep = 1; }      /* the page below it opens again on its line */
static void folk_step(Menu *m) {
    s32 n = folk_find(folk_track, folk_car), i, by = D_8004BC84 & 0x10 ? n - 1 : D_8004BC84 & 0x40 ? 1 : 0;
    theirs_on();
    for (i = 0; i < n; i++) if (folk_seek ? ghost_picked(folk[i].key) : folk_key[0] && key_same(folk[i].key, folk_key)) { folk_at = i; break; }
    if (folk_at >= n) folk_at = 0;
    if (by && n > 1) { folk_at = (folk_at + by) % n; func_80047304(5); } else if (i >= n) return;      /* nobody is lit by name yet: the first line */
    folk_seek = 0;
    for (i = 0; i < 3; i++) folk_key[i] = folk[folk_at].key[i];
}
static void folk_watch(Menu *m) {
    if (folk_find(folk_track, folk_car) <= folk_at || folk_lap() != 1) { func_80047304(4); return; }
    ghost_pick(folk[folk_at].key);
    show_lap(m->up, folk_track, folk_car, FOLK | (folk_record() ? 0 : SECOND));
}
static void folk_draw(Menu *m) {
    s32 i, is, n = folk_find(folk_track, folk_car), from = folk_at < ROWS ? 0 : folk_at - ROWS + 1;
    u8 on[64];
    top(m);
    title(0, "Driver", 180); title(0, "Best Lap", 330); title(0, "Gap", 480);
    for (i = from; i < n && i < from + ROWS; i++) {
        Name *who = name_find(folk[i].key);
        next_row(i - from);
        if (i == folk_at) lit_bar(i - from);
        number(i + 1, 44, D_80091978);
        put(1, who ? who->name : folk[i].key, 180, D_80091974);
        clock_at(folk[i].time, 330);
        is = folk[i].time - folk[0].time;
        func_800264A0(D_80054B6C, is ? "%d.%.2d" : (const char *)none, is / 100, is % 100);
        put(is ? 3 : 1, D_80054B6C, 480, D_80091974);
    }
    func_800342C0(on, map_name(folk_track));      /* one buffer of the game's for both names */
    is = n ? folk_lap() : 0;
    func_800264A0(D_80054B6C, "%s, %s.   Up / Down: driver.   %s   \xA3 Back.", on, func_8001BFD8(folk_car), is < 0 ? "..." : is ? "$ Watch the lap." : "No lap saved.");
    func_80068620(D_80054B6C, 1);
}

static void map_draw(Menu *m) {              /* the cars on one track, the fastest first; those without a record last, in the game's order */
    u8 hint[128];
    s32 i, k;
    if (track_seen != m->at) { first = chosen = 0; track_seen = m->at; }
    for (i = 0; i < kinds; i++) {
        CarRow x = row_of(3, m->at, kind[i]);
        for (k = i; k > 0 && x.time && (!car_rows[k - 1].time || car_rows[k - 1].time > x.time); k--) car_rows[k] = car_rows[k - 1];
        car_rows[k] = x;
    }
    for (i = 0; seek && i < kinds; i++) if (P_CAR(car_rows[i].car) == seek - 1) { chosen = i; seek = 0; lit_in(); }
    top(m);
    title(0, "Car", 180); title(0, "Record", 330); title(0, "Driver", 445); title(0, "Claudio", 560);
    for (i = first; i < kinds && i < first + ROWS; i++) {
        next_row(i - first);
        if (i == chosen) lit_bar(i - first);
        place(car_rows[i].place, 44, D_80091978);
        put(1, func_8001BFD8(car_rows[i].car), 180, D_80091974);
        record(&car_rows[i], 330, 445);
        clock_at(his_time(&car_rows[i]), 560);
    }
    func_80066CE4(func_80085354(), 1);
    way_says();
    func_800264A0(hint, "Left / Right: map.  Circle: %s.  %s  %s\xA3 Back.", WAY_OTHER, lit_says(), his_says());
    func_80068620(hint, 1);
}

/* < 0: a comes before b; 0: a true tie. The mean of the places as it is, not as it is shown; then more tracks; then more first places */
static s32 against(const CarRow *a, const CarRow *b) {
    s32 d = a->maps && b->maps ? a->sum * b->maps - b->sum * a->maps : 0;
    return d ? d : a->maps != b->maps ? b->maps - a->maps : b->firsts - a->firsts;
}
static void board_draw(Menu *m) {
    s32 i, k, t, from = m->at * ROWS;
    for (i = 0; i < kinds; i++) {
        CarRow x = { 4, 0, kind[i] };
        for (t = 0; t < P_TRACKS; t++) if ((k = bests[t][P_CAR(kind[i])].place)) { x.sum += k; x.maps++; x.firsts += k == 1; }
        for (k = i; k > 0 && against(&x, &car_rows[k - 1]) < 0; k--) car_rows[k] = car_rows[k - 1];
        car_rows[k] = x;
    }
    for (i = 0; i < kinds; i++) car_rows[i].place = !car_rows[i].maps ? 0 : i && !against(&car_rows[i - 1], &car_rows[i]) ? car_rows[i - 1].place : i + 1;
    top(m);
    title(0, "Car", 190); title(0, "Average Place", 345); title(0, "Maps", 455); title(0, "First Places", 555);
    for (i = from; i < kinds && i < from + ROWS; i++) {
        CarRow *r = &car_rows[i];
        s32 n = r->maps, tenths = n ? (r->sum * 20 + n) / (2 * n) : 0;
        next_row(i - from);
        place(r->place, 44, D_80091978);
        put(1, func_8001BFD8(r->car), 190, D_80091974);
        func_800264A0(D_80054B6C, n ? "%d.%d" : (const char *)none, tenths / 10, tenths % 10);
        put(n ? 3 : 1, D_80054B6C, 345, D_80091974);
        func_800264A0(D_80054B6C, "%d/%d", n, P_TRACKS);
        put(1, D_80054B6C, 455, D_80091974);      /* the letters of the numbers have no "/" */
        number(r->firsts, 555, D_80091974);
    }
    func_80068620("Left / Right: more cars.   \xA3 Back.", 1);
}

/* from pages(), when the menus are built. 0 = this console has 2 MB: src/primati.c is not running, the old pages stay */
#define CUP_PAGE PAGE(6)                    /* the tournament, before it starts */
#define DUO_PAGE PAGE(7)                    /* the laps of a race with two */
extern Menu D_8009D28C;                      /* Options */
#define RULE_PAGE PAGE(8)                   /* and its rules, in Options */
static void rule_press(Menu *), choices_open(Menu *), rule_step(Menu *), rule_page(Menu *);
static void duo_press(Menu *), duo_step(Menu *), duo_page(Menu *);
static void hunt_section(void), cup_press(Menu *), cup_step(Menu *), cup_page(Menu *);              /* src/caccia.c */
#define TOURNAMENT_LINE 0x49                 /* a line of text the game never shows: tools/disco.py writes "Tournament" there */
static s32 records_section(void) {
    static const u8 names[6][16] = { "Records", "Drivers", "Cars", "Maps", "Car Leaderboard", "All Drivers" };
    void *p = func_80026D20(16);             /* with 8 MB all the working memory is above a console's 2 */
    s32 i, big = (u32)p >= 0x80200000;
    if (p) func_80027300(p);
    if (!big) return 0;
    func_8003408C(theirs_gone, 0); theirs = func_80026D20(PILOTS * sizeof(Block)); theirs_moved();
    for (i = 0; i < 6; i++) func_80046734(PAGE(i), names[i], -1, 0, i ? PAGE(0) : MAIN, 0, 1, 0, i == 0);
    for (i = 0; i < 2; i++) func_80046B24(PAGE(1), 0, -1, pilots_old, -1);
    func_800470E4(PAGE(1), pilots_open, pilots_step, pilots_draw, 0);
    for (i = kinds = 0; i < ALL_CARS; i++) if (first_of(i) == i) { kind[kinds++] = i; func_80046B24(PAGE(2), 0, NAME_OF(i), watch_go, -1); }
    for (i = 0; i < P_TRACKS; i++) func_80046B24(PAGE(3), 0, i < TRACKS ? D_8005B3D4[i] + 0x27 : NINTH_LINE, watch_go, -1);
    for (i = 0; i < kinds; i += ROWS) func_80046B24(PAGE(4), 0, -1, 0, -1);      /* a line = eleven cars, as in the page of the drivers */
    func_800470E4(PAGE(2), strip_open, strip_step, car_draw, 0);
    func_800470E4(PAGE(3), strip_open, strip_step, map_draw, 0);
    func_800470E4(PAGE(4), 0, pilots_step, board_draw, 0);
    func_80046734(CUP_PAGE, (const u8 *)"Tournament", -1, 0, 0, 0, 1, 0, 0);
    func_80046B24(CUP_PAGE, 0, -1, cup_press, -1);
    func_800470E4(CUP_PAGE, choices_open, cup_step, cup_page, 0); func_800470FC(CUP_PAGE, 0);
    func_80046734(DUO_PAGE, (const u8 *)"Laps", -1, 0, 0, 0, 1, 0, 0);
    func_80046B24(DUO_PAGE, 0, -1, duo_press, -1);
    func_800470E4(DUO_PAGE, choices_open, duo_step, duo_page, 0); func_800470FC(DUO_PAGE, 0);
    func_80046734(RULE_PAGE, (const u8 *)"Two Players", -1, 0, &D_8009D28C, 0, 1, 0, 0);
    func_80046B24(RULE_PAGE, 0, -1, rule_press, -1);
    func_800470E4(RULE_PAGE, choices_open, rule_step, rule_page, 0); func_800470FC(RULE_PAGE, 0);
    for (i = 1; i < 5; i++) { func_800470FC(PAGE(i), 0); func_80046D4C(PAGE(0), names[i], -1, PAGE(i), 0, -1); }
    func_80046B24(PAGE(5), 0, -1, folk_watch, -1);
    func_800470E4(PAGE(5), folk_open, folk_step, folk_draw, 0); func_800470FC(PAGE(5), 0);
    func_800470E4(PAGE(0), section_open, section_step, section_draw, 0);
    func_800470FC(PAGE(0), 0);
    D_8009B92C.up = PAGE(1);                 /* add a driver, his trophies and scores: from the page of the drivers */
    MAIN->line[0].id = RECORDS_LINE;
    MAIN->line[0].p[1] = (s32)PAGE(0);
    hunt_section();
    return 1;
}
