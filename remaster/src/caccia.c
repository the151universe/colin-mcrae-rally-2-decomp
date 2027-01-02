/* caccia.c — part of pages.c, only with --record: the order of the menus, Single Race and the records looked at.
 * hunting a record and a single race are one thing, and so is the time trial. So Arcade has two
 * lines, Single Race and Tournament. Single Race asks how many: one is the game's time trial (mode 7: no computer drivers, any track), with what Record Hunting had: the run-up before the line, and
 * after a record try again or the next random track (src/ancora.c). Two is its race on the split screen (mode 6). */
#define FN(m) ((void **)((m) + 1))           /* a menu's four routines: opening, every picture, drawing, closing */
void func_80060FF4(s32 mode); void func_80060FC8(s32 players); void func_80061044(s32); void func_8008403C(s32 line); void func_8008AB10(Menu *); void func_8001CFF4(s32 player, s32 car);
extern u32 D_8004D9E8; extern Menu D_800A1EA8; u8 func_8001CAE0(void); u8 func_80060F88(void);
void func_8008AA74(Menu *); void func_80020E34(s32); void func_80020E94(s32); void func_8007F9C8(void);
extern u8 D_8009D0BC[]; void func_800657E8(s32 rivals); void func_800657C0(s32 laps); void func_80065798(s32 group); void func_80020EF8(s32 race); void func_80065934(s32 rule); void func_80061460(s32 helps); void func_80019B00(void *at, s32 with, s32 size);
#define RECORDS_AT 2                         /* its line in the main menu: order() */
#define HUNT_THERE (main_step != 0)          /* records_section() ran: 8 MB */

static s32 laps_of(s32 t, s32 k) {           /* everybody's: they are only in the drivers' files */
    s32 i, n = 0;
    for (i = 0; i < people; i++) if (got[i] == 1 && theirs[i].magic == P_MAGIC) n += theirs[i].p[t][k].laps;
    return n;
}
static s32 paint_of(s32 k) {                 /* the real car as this driver has it: the colour he looked at last, else the first; -1 = locked */
    s32 i;
    for (i = 0; i < ALL_CARS; i++) if (P_CAR(i) == k && has(i)) return liked[i] && has(liked[i] - 1) ? liked[i] - 1 : i;
    return -1;
}
static void look(Menu *tracks, s32 all) {                    /* what src/ancora.c picks from, here and between two races: only the menus know it */
    /* tracks: the Time Trial's or the race's in two: its opening knows which are unlocked, and whether there is a ninth */
    s32 t, k;
    ((void (*)(Menu *, s32))FN(tracks)[0])(tracks, 0);
    HUNT->open = 0;
    for (t = 0; t < P_TRACKS && t < tracks->lines; t++) if (tracks->line[t].flags & 1) HUNT->open |= 1 << t;
    for (k = 0; k < P_CARS; k++) {
        HUNT->paint[k] = paint_of(k);
        if (all) for (t = 0; t < P_TRACKS; t++) HUNT->driven[t][k] = laps_of(t, k);
    }
    HUNT->known |= all;
}

static void single(Menu *m) {                 /* a track is picked: one player's list, or the race's with two */
    s32 i, car = func_8001EA1C(0);
    HUNT->on = HUNT->cup = HUNT->endless = 0;
    if (m != &D_800A3808 && !(m == &D_800A3638 && (func_8001CAE0() & 0xFF) == 6)) return;
    theirs_on();
    for (i = 0; i < people && got[i]; i++) ;
    look(m, i == people);
    HUNT->track = m->at; HUNT->car = car; HUNT->real = P_CAR(car); HUNT->any = 1; HUNT->ahead = 0; HUNT->why = 1; HUNT->watch = 0;
    HUNT->on = 1;
}
static void players_go(Menu *m) {            /* the page is the same for the two lines of Arcade; arcade_close() has said which it is */
    if (D_800A1B08.at) { func_8008AA74(m); func_800657E8(0); return; }      /* the tournament: no computer drivers */
    func_80060FF4(m->at ? 6 : 7); func_8008AA74(m);
}
static s32 cup_tracks, cup_cars;             /* what is chosen on its page: which tracks, whether the cars change */
static const u8 cup_many[] = { 9, 9, 5, 3 };
extern Menu D_800A3468;                      /* the game's page of the championship's groups */
/* our three pages of choices (the tournament, the laps with two, its rules) */
static s32 row_lit;                              /* the lit line */
void func_8008CDE0(s32 pad);
static void choices_open(Menu *m) { row_lit = 0; func_8008CDE0(0); }      /* the first driver's pad: after the second one's cars and gears the menus listened to his only (31/12) */
static s32 moved(s32 rows) {                 /* up and down light another line; left and right are given back, -1 and 1 */
    s32 by = D_8004BC84 & 0x10 ? rows - 1 : D_8004BC84 & 0x40 ? 1 : 0;
    if (by) { row_lit = (row_lit + by) % rows; func_80047304(5); return 0; }
    return D_8004BC84 & 0x80 ? -1 : D_8004BC84 & 0x20 ? 1 : 0;
}
static void choice(s32 i, const void *what, const void *now) {
    next_row(i);
    if (i == row_lit) lit_bar(i);
    put(1, what, now ? 180 : 320, D_80091974);
    if (now) put(1, now, 420, D_80091974);
}
#define CHANGE "Up / Down: line.   Left / Right: change.   \xA3 Back."
static u32 dice(u32 of) { HUNT->dice = HUNT->dice * 1103515245 + 12345; return (HUNT->dice >> 16) % of; }
/* in the place of FRONTEND/8008C78C, which after the cars and the gears gave the page of the championship's two groups of tracks: the tournament starts at once, from the first track. As far as here the
 * mode was the championship's (5); it is raced as Single Race is, 7 alone and 6 with two, so no points, no cups, no rivals (src/ancora.c) */
static void cup_start(void) {
    s32 i, k, n, r, back = HUNT->back, car;
    u8 paints[P_CARS];
    theirs_on();
    for (i = 0; i < people && got[i]; i++) ;
    func_80060FF4(7); look(&D_800A3808, i == people);      /* the list of the time trial: all the tracks there are, */
    HUNT->open = (1 << D_800A3808.lines) - 1;               /* «all circuits in order»: the locked ones too */
    func_80060FF4((func_8001CAC8() & 0xFF) > 1 ? 6 : 7); func_80065934(0); func_80061460(0); func_800657E8(0); func_800657C0(3);
    HUNT->back = back; HUNT->endless = 0;
    for (i = 0; i < P_TRACKS; i++) HUNT->turns[i] = i;
    if (cup_tracks) for (i = P_TRACKS - 1; i > 0; i--) { k = dice(i + 1); r = HUNT->turns[i]; HUNT->turns[i] = HUNT->turns[k]; HUNT->turns[k] = r; }
    HUNT->many = cup_many[cup_tracks];
    for (i = n = 0; i < P_CARS; i++) if (HUNT->paint[i] >= 0) paints[n++] = HUNT->paint[i];
    for (i = 0; i < P_TRACKS; i++) for (k = 0; k < 2; k++) do HUNT->rides[k][i] = paints[dice(n)]; while (n > 2 && ((i && HUNT->rides[k][i] == HUNT->rides[k][i - 1]) || (k && HUNT->rides[1][i] == HUNT->rides[0][i])));      /* never the one before, nor the other driver's */
    if (cup_cars) for (k = 0; k < (func_8001CAC8() & 0xFF); k++) func_8001CFF4(k, HUNT->rides[k][0]);
    func_80065798(HUNT->turns[0] / 3); func_80020EF8(HUNT->turns[0] % 3); room9(HUNT->turns[0] == TRACKS);
    car = func_8001EA1C(0);
    HUNT->track = HUNT->turns[0]; HUNT->car = car; HUNT->real = P_CAR(car); HUNT->any = 1; HUNT->ahead = 0; HUNT->why = 1; HUNT->watch = 0;
    func_80019B00(HUNT->laps3, 0, sizeof HUNT->laps3);
    HUNT->cup = cup_cars ? 3 : 1; HUNT->on = 1;
    func_80047234((Menu *)D_8009D0BC);
}
/* The page before it. «start» is row_lit, so one
 * press goes as before. In the place of FRONTEND/8008C78C, which gives the page after the cars and the gears */
void *cup_go(void) { CUP_PAGE->up = D_800A3468.up; return CUP_PAGE; }
static void cup_turn(s32 by) {
    if (row_lit == 1) cup_tracks = (cup_tracks + by + 4) % 4;
    if (row_lit == 2) cup_cars ^= 1;
    if (row_lit == 3) HUNT->back ^= 1;
    func_80047304(row_lit ? 5 : 4);
}
static void cup_press(Menu *m) { if (row_lit) cup_turn(1); else cup_start(); }
static void cup_step(Menu *m) { s32 by = moved(4); theirs_on(); if (by && row_lit) cup_turn(by); }
static void cup_page(Menu *m) {
    static const char *const what[] = { "Start", "Tracks", "Cars", "Direction" }, *const which[] = { "All nine, in order", "All nine, shuffled", "Five at random", "Three at random" };
    s32 i;
    top(m);
    title(0, "Three laps a track, the best ones added up", 320);
    for (i = 0; i < 4; i++) choice(i, what[i], i == 0 ? 0 : i == 1 ? which[cup_tracks] : i == 2 ? cup_cars ? "Another at random every track" : "The one you chose" : HUNT->back ? "Backwards" : "Normal");
    func_80068620(row_lit ? CHANGE : "Up / Down: options.   $ Start.   \xA3 Back.", 1);
}
/* Single Race with two, after the track: start and the laps, one to ten or without end, kept with the game's own options (11 = without end). The game's page of the rules (who wins, catch up) is in Options, src/pagine.c */
#define ENDLESS 11
s32 func_800611EC(void); void func_80061204(s32 laps); void *func_80089E7C(void); s32 func_80021724(void);
void *duo_go(void) { DUO_PAGE->up = &D_800A3638; return DUO_PAGE; }      /* in the place of FRONTEND/8008C7B0, which gives the page after the track */
static void duo_turn(s32 by) {
    if (func_80021724()) { func_80047304(4); return; }      /* another rule than the laps */
    func_80061204((func_800611EC() - 1 + by + ENDLESS) % ENDLESS + 1);
    func_80047304(5);
}
static void duo_press(Menu *m) {
    s32 laps = func_800611EC();
    if (row_lit) { duo_turn(1); return; }
    func_800657E8(0);
    HUNT->endless = laps >= ENDLESS && !func_80021724();
    func_800657C0(laps >= ENDLESS ? 10 : laps);
    func_80047234(func_80089E7C());
}
static void duo_step(Menu *m) { s32 by = moved(2); theirs_on(); if (by && row_lit) duo_turn(by); }
static void duo_page(Menu *m) {
    s32 laps = func_800611EC();
    top(m);
    choice(0, "Start", 0);
    func_800264A0(D_80054B6C, func_80021724() ? "The rule chosen in Options" : laps >= ENDLESS ? "Endless" : "%d", laps);
    choice(1, "Laps", D_80054B6C);
    func_80068620(row_lit ? CHANGE : "Up / Down: laps.   $ Start.   \xA3 Back.", 1);
}
/* what was asked before every race with two and nobody ever changed, in Options now: who wins (the first at the end; who opens a gap of so many seconds; who leads for so many laps) and catch up: the one behind gets up to 5% more
 * push, the one ahead up to 5% less (GAME/8008085C). The game's own numbers of them, and its words. Its page (D_800A3BA8) stands on the strip of the drivers, over the one of Options it could not be read */
s32 func_800614DC(void); s32 func_800614F4(void); void func_80061488(s32); void func_800614B0(s32); void func_80065958(s32); void func_80065980(s32); u8 func_8001CEE4(void); extern Menu D_8009D28C;
static void rule_set(s32 mode, s32 by) {     /* its number too: the race reads another place than the one that is kept */
    s32 n = ((mode == 1 ? func_800614DC() : func_800614F4()) + 9 + by) % 10 + 1;
    func_80065934(mode);
    if (mode == 1) { func_80065958(n); func_80061488(n); }
    if (mode == 2) { func_80065980(n); func_800614B0(n); }
}
static void rule_turn(s32 by) {
    s32 mode = func_80021724();
    if (row_lit == 0) rule_set((mode + by + 3) % 3, 0);
    else if (row_lit == 1) { if (!mode) { func_80047304(4); return; } rule_set(mode, by); }
    else func_80061460(!func_8001CEE4());
    func_80047304(5);
}
static void rule_press(Menu *m) { rule_turn(1); }
static void rule_step(Menu *m) { s32 by = moved(3); if (by) rule_turn(by); }
static void rule_page(Menu *m) {
    s32 mode = func_80021724();
    top(m);
    title(0, row_lit == 2 ? "The car behind gets a little more push, the one ahead a little less" : "How a race with two is won", 320);
    choice(0, func_80034044(0x18C), func_80034044(0x18D + mode));
    func_800264A0(D_80054B6C, mode ? "%d" : "Chosen before the race", mode == 1 ? func_800614DC() : func_800614F4());
    choice(1, func_80034044(mode == 1 ? 0x18A : mode == 2 ? 0x18B : 0x17E), D_80054B6C);
    choice(2, func_80034044(0x187), func_80034044(0x11C + (func_8001CEE4() != 0)));
    func_80068620(CHANGE, 1);
}
static void arcade_close(Menu *m, u8 back) {  /* in the place of 800840C0, which read the mode from the line */
    if (back) return;
    func_80061044(0);
    func_80060FF4(m->at ? 5 : 7);
    func_80020E34(0); func_80020E94(0);
}
static void to_track(s32 track) {
    u8 f[8];                                 /* all that the routine reads of the menu of the tracks is its line */
    f[7] = track;
    if (track == 8) pick9((Menu *)f); else pick8((Menu *)f);
}
/* A record looked at: cross on the lit line of Cars and Maps. The race is the Time Trial's, one car alone, and src/fantasma.h puts
 * the car on the lap. Nothing of it is written: the car is not said to the driver's file either (8001CFF4 would), and with no driver chosen yet a guest sits in, as in the game's demonstration (FRONTEND/8008C814) */
#define SITS D_8004E354[D_8004E050[0].slot]
#define GUEST_IN (D_8004E050[0].slot != 15 && *(u32 *)(SITS.name + 4) >> 21 & 1)
static void show_lap(Menu *m, s32 track, s32 car, s32 how) {      /* how: CLAUDIOS, SECOND, FOLK; the caller knows that the lap is there */
    func_80060FF4(7); func_80060FC8(1); func_80061044(0);
    if (D_8004E050[0].slot == 15) { func_800632D4(0, -1); func_800638E0(0); func_800618A0(0, 1); func_80061738(0, (const u8 *)"rec"); D_8004E350[D_8004E050[0].slot] = 0; }
    D_8004E050[0].low = (D_8004E050[0].low & ~63) | car;
    rivals();
    HUNT->on = HUNT->cup = 0; HUNT->watch = (m == PAGE(3) ? 3 : 2) | how;
    HUNT->peek = track + 1;                  /* watch_back() */
    to_track(track);
}
static void folk_go(Menu *m, s32 track, s32 car) {      /* the page of the drivers, over this one */
    folk_track = track; folk_car = car; folk_at = folk_key[0] = 0;
    PAGE(5)->up = m;
    func_80047234(PAGE(5));
}
static void watch_go(Menu *m) {
    const CarRow *r = &car_rows[chosen];
    if (folk_find(r->track, r->car) > 1) folk_go(m, r->track, r->car);
    else if (lit_lap() == 1) show_lap(m, r->track, r->car, 0);
    else func_80047304(4);
}
static void watch_back(s32 page) {           /* the page he came from, on the same line. HUNT->peek is still the part of the lap: a track, or on the second card two a track (PART_TWO in src/fantasma.h) */
    s32 i, paint = D_8004E050[0].low & 63, car, track = HUNT->peek > P_TRACKS ? (HUNT->peek - 1 - P_TRACKS) >> 1 : HUNT->peek - 1, folks = HUNT->watch & FOLK;
    HUNT->watch = 0;
    if (PRIM->raced) { D_8004D9E8 = PRIM->total; PRIM->raced = 0; }      /* the time played: the game has counted this one too */
    car = P_CAR(paint);
    if (GUEST_IN) { SITS.name[0] = 0; D_8004E050[0].slot = 15; }
    if (page == 3) { PAGE(3)->at = track_seen = track; seek = car + 1; }
    else for (chosen = track, i = 0; i < kinds; i++) if (P_CAR(kind[i]) == car) PAGE(2)->at = i;
    keep = 1;
    PAGE(0)->at = page - 1; MAIN->at = RECORDS_AT; func_8008403C(RECORDS_AT);
    if (folks) { folk_go(PAGE(page), track, paint); folk_seek = 1; } else func_80047234(PAGE(page));
}
static void *main_step;
static void main_back(Menu *m) {             /* after a race the game opens the main menu */
    HUNT->on = HUNT->cup = 0; if (!HUNT->watch) HUNT->back = 0;      /* no run-up in a rally */
    if (HUNT->watch) watch_back(HUNT->watch & 3); else ((void (*)(Menu *))main_step)(m);
}
#define COPY(to, from) func_80019B4C(to, from, sizeof(Line))
static void hunt_section(void) {             /* from records_section(): the console has 8 MB */
    s32 i;
    Menu *a = &D_800A1B08;
    Line first;
    COPY(&first, &a->line[0]); COPY(&a->line[0], &a->line[1]); COPY(&a->line[1], &first);
    a->line[1].id = TOURNAMENT_LINE; a->line[1].p[1] = (s32)&D_800A1EA8;      /* how many: the same page as Single Race */
    a->lines = 2;
    for (i = 0; i < 6; i++) if (D_800A1EA8.line[i & 1].p[i >> 1] == (s32)func_8008AA74) D_800A1EA8.line[i & 1].p[i >> 1] = (s32)players_go;
    FN(a)[3] = arcade_close;
    main_step = FN(MAIN)[1];
    FN(MAIN)[1] = main_back;
}
/* The cheats without Mirror Tracks: the third of the game's eight; the page's
 * lines after it go up by one, and its switch is off, whatever the card says */
#define MIRROR 2
void func_80061324(void); void func_80061338(Menu *, u8 back); void func_800612DC(s32 cheat, u8 on); u8 func_8001CE9C(s32 cheat); extern Menu D_8009E84C;
#define SWITCH(m, i) ((u8 *)(m))[0x1B + 20 * (i)]
static void cheats_open(Menu *m) { s32 i; func_80061324(); for (i = 0; i < 7; i++) SWITCH(m, i) = func_8001CE9C(i + (i >= MIRROR)) != 0; }
static void cheats_close(Menu *m, u8 back) {
    s32 i;
    if (back) { func_80061338(m, back); return; }
    for (i = 0; i < 7; i++) func_800612DC(i + (i >= MIRROR), SWITCH(m, i));
}
/* in the place of the last call of FRONTEND/8008C998: every page is made, and the cursors stand on the last kind of game by the old lines */
void order(void) {
    static const u8 now[] = { 1, 2, 0, 4, 5 };        /* rally, arcade, records, options, credits: the game's own numbers of them */
    Line was[5];
    s32 i, k, n = 0, on = MAIN->line[MAIN->at].p[0], many = MAIN->lines;
    func_8007F9C8();
    if (many > 5 || !HUNT_THERE) return;
    if (func_80060F88() & 0xFF) on = 2;      /* the console was just switched on */
    for (i = 0; i < many; i++) COPY(&was[i], &MAIN->line[i]);
    for (k = 0; k < 5; k++) for (i = 0; i < many; i++) if (was[i].p[0] == now[k]) { if (now[k] == on) MAIN->at = n; COPY(&MAIN->line[n++], &was[i]); }
    func_8008403C(MAIN->at);
    func_80046D4C(&D_8009D28C, (const u8 *)"Two Players", -1, RULE_PAGE, 0, 0);
    for (i = MIRROR; i < 7; i++) COPY(&D_8009E84C.line[i], &D_8009E84C.line[i + 1]);
    D_8009E84C.lines = 7; FN(&D_8009E84C)[0] = cheats_open; FN(&D_8009E84C)[3] = cheats_close; func_800612DC(MIRROR, 0);
    D_800A1B08.at = HUNT->cup || func_8001CAE0() == 5;
}
