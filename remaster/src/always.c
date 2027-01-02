/* always.c — in memory from the first menu on (ALWAYS in tools/disco.py, brought by menu_start in resident.c): saving on its own,
 * and the drivers' real names wherever the game writes their three letters.
 *
 * Saving: the game says "this changed" (D_8004925D the settings file, D_8004E350 a driver's file); saver() runs once a
 * picture and writes, a piece at a time, with the console's own memory card library working in the background: the
 * race never stops and nobody is asked anything. A write that fails is tried again.
 * Only opening a file stops the game, for more than a picture (23 ms, 29/12): while a race is driven a driver's file waits for a lap done
 * (saver(), below).
 * Before it writes the settings file it reads the one on the card and keeps the best of the two: a saved moment of the
 * emulator taken up again has the records of its day in memory, and must not put them over the newer ones. */
#include "drivers.h"
#include "skins.h"
typedef void Draw(s32 font, const void *text, s32 x, s32 y, const void *colour, s32 align);     /* whole numbers: less code */
s32 func_80042830(s32 card, const void *file, s32 mode);             /* open */
void func_800429B8(void);                                            /* close */
void func_80042C64(const void *from, u16 at, s32 size);              /* write */
void func_800429FC(void *to, s32 at, s32 size);                      /* read */
void func_80019B4C(void *to, const void *from, s32 size);
s32 func_80043138(s32 no_wait, s32 *what, s32 *result);              /* is it done? */
s32 func_8003EC68(s32 card);                                         /* look at the card again */
s32 func_8003EDB4(const void *file, s32 card, void *data, s32 at, s32 size, const void *title);
extern volatile s32 D_8005A8CC;              /* what the memory card library is doing */
extern s32 D_8005A8E0;                       /* its open file, or -1 */
extern s32 D_8005A8C0;                       /* how its last work ended */
#define NEW_CARD 3
#define SETTINGS_FILE 4

typedef struct { u8 *from; u16 at, size; } Part;
static u32 last[32];                         /* the table's last 128 bytes, without the day */
static const Part settings[4] = {
    { (u8 *)0x801FF500, 0x1600, 0x980 }, { (u8 *)last, 0x1F80, 0x80 }, { (u8 *)0x801FF400, CARD_NAMES, 0x100 }, { (u8 *)0x8004C64C, 0x200, 0x1400 },
};
/* CARD (tools/disco.py): 0xA00 bytes, just before this program: what is read from the card */
#define READS 4
static const Part reads[READS] = { { (u8 *)CARD, 0x1600, 0xA00 }, { (u8 *)CARD, 0x200, 0xA00 }, { (u8 *)CARD, 0xB80, 0x780 }, { (u8 *)CARD, CARD_NAMES, 0x100 } };
static s8 job = -1;                          /* 0-3 a driver, 4 the settings, -1 nothing */
static u8 step;
static s16 pause;

/* A driver's file is read here too, in the background: src/pilots.c asks (reading = 1) and looks later (2 done, 3 not). */
#define BOOK 5
u8 reading, books_old;                       /* books_old, for src/pilots.c: 1-4 = this driver in memory is being written (one a picture at most) */
const u8 *reading_file;
void *reading_to;

static u8 *changed(s32 i) { return i == SETTINGS_FILE ? &D_8004925D : &D_8004E350[i]; }

/* the game's mark of a whole file: the same words every time, so a file caught half written is still good */
static void seal(u32 *p, u32 *end) {
    if (!p[0]) { p[0] = 0xAA000151; p[1] = 0x69000151; }
    end[0] = ~p[0]; end[1] = ~p[1];
}

#define BLOCK 0x8004C64C
#define STAGES 0x728                         /* in the block: the rally stages' records, 8 x 11, and at 0x9E8 their split times */
typedef struct { u8 name[4]; u32 what : 7, time : 16, rest : 9; } StageRec;
static void take(void) {                     /* the piece just read: whatever is better there comes into memory */
    static u8 better[88];
    s32 i, k;
    if (step == 0) {
        CarRecs *c = (CarRecs *)CARD;
        k = today(c->today);                 /* put there by whoever started the game: the day, never in the sum */
        if (k) RECS->today = k;
        c->today = 0;
        if (c->magic != MAGIC || c->sum != records_sum(c)) return;
        for (i = 0; i < TRACKS; i++) for (k = 0; k < CARS; k++) offer(i, k, c->r[i][k].time, c->r[i][k].name, c->r[i][k].automatic, c->day[i][k]);
        for (i = 0; i < DRIVERS; i++) if (c->laps[i].name[0]) for (k = 0; k < DRIVERS; k++) {
            u16 *a = c->laps[i].car, *b = RECS->laps[k].car;
            if (!RECS->laps[k].name[0]) func_80019B4C(&RECS->laps[k], &c->laps[i], sizeof(Laps));
            else if (!key_same(RECS->laps[k].name, c->laps[i].name)) continue;
            for (k = 0; k < CARS + TRACKS; k++) if (a[k] > b[k] && (k >= CARS || column_of(k) == k)) b[k] = a[k];      /* a paint's laps are its car's: tidy() (src/pilots.c) */
            break;
        }
    } else if (step == 1) {
        StageRec *c = (StageRec *)(CARD + STAGES), *m = (StageRec *)(BLOCK + STAGES);
        u32 *a = (u32 *)(CARD + 0xCC), *b = (u32 *)(BLOCK + 0xCC);
        s32 good = *(u32 *)CARD == 0x426C15B2;
        for (i = 0; i < 88; i++, c++, m++) { better[i] = good && c->time < m->time; if (better[i]) *m = *c; }
        if (good) for (i = 0; i < 2; i++) if (a[i] > b[i]) b[i] = a[i];        /* what has been unlocked only grows */
    } else if (step == 2) {
        for (i = 0; i < 88; i++) if (better[i]) func_80019B4C((void *)(BLOCK + 0x9E8 + 20 * i), (void *)(CARD + 0x9E8 - 0x980 + 20 * i), 20);
    } else {
        Names *c = (Names *)CARD;
        if (c->sum == names_sum(c)) for (i = 0; i < NAMED; i++) if (c->n[i].key[0] && !name_find(c->n[i].key)) name_set(c->n[i].key, c->n[i].name);
    }
}

static void ready(void) {                    /* all is in memory: the marks of a good file */
    u32 *p = (u32 *)BLOCK, now = RECS->today;
    s32 k;
    p[0] = 0x426C15B2; p[1] = 0x13A8;
    seal(p + 2, p + 0x13A0 / 4);
    rec_sync();
    RECS->today = 0;
    RECS->magic = MAGIC;
    RECS->sum = records_sum(RECS);
    for (k = 0; k < 32; k++) last[k] = ((u32 *)RECS)[0x980 / 4 + k];
    RECS->today = now;
    NAMES->sum = names_sum(NAMES);
}

static void next(void) {                     /* the piece of this step: read, or written */
    if (job == SETTINGS_FILE) {
        const Part *p = step < READS ? &reads[step] : &settings[step - READS];
        if (step == READS) ready();
        if (step < READS) func_800429FC(p->from, p->at, p->size);
        else func_80042C64(p->from, p->at, p->size);
    } else if (job == BOOK) func_800429FC(reading_to, 0x200, 0x680);
    else func_80042C64(&D_8004E354[job], 0x200, 0x680);
}

static void stop(s32 bad) {
    func_800429B8();
    if (job == BOOK) reading = bad ? 3 : 2;
    else if (bad) { *changed(job) = 1; pause = 120; }
    job = -1;
}

/* Opening a file, with room: the game keeps its stack in the console's 1 KB of fast memory, and where saver() runs some 400 bytes
 * of it are left. A real console's own routine that opens a file needs more than that on a file just made (an emulator's stand-in for it
 * needs none): it ran off the bottom, and the game jumped into nothing with the music still playing.
 * So the opening, and the making of a new file, run with the stack on CARD: nothing is being read there while no job is on.
 * A saved moment of the emulator taken up again: the card is a new one for the library. A file still opens, but every reading and writing ends with NEW_CARD
 * until somebody takes it: here, at the next try. (With the records by driver src/primati.c card() has done it before, in the background.) */
s32 roomy(const u8 *file, u32 *data);        /* open_file(file, data) with the stack at the top of CARD */
__attribute__((used)) s32 open_file(const u8 *file, u32 *data) {      /* data: what to make the file from if it is not there; 0 = do not make it */
    static const struct { u16 size; u8 title[14]; } kind[2] = { { 0x13A8, "CMR2 Settings" }, { 0x64C, "CMR2 Driver" } };
    s32 r, k = data > (u32 *)0x8004C64C;       /* the drivers come after the settings in memory */
    if (D_8005A8C0 == NEW_CARD) func_8003EC68(0);
    r = func_80042830(0, file, 1);
    if (r == 5 && data) {                    /* a new file */
        func_8003EDB4(file, 0, data, 0, kind[k].size, kind[k].title);
        r = func_80042830(0, file, 1);
        step = READS;                        /* nothing to keep */
    }
    if (r) func_8003EC68(0);
    return r;
}

static void start(s32 i) {
    static const u8 file[] = "BASLUS-01222-SETTING";
    u32 *p = i == SETTINGS_FILE ? (u32 *)0x8004C64C : (u32 *)&D_8004E354[i];
    const u8 *name = i == SETTINGS_FILE ? file : driver_file[i];
    *changed(i) = 0;
    if (i == SETTINGS_FILE) {
        ready();
    } else {
        if (!D_8004E354[i].name[0] || p[5] >> 21 & 1 || !name[0]) return;       /* nobody, or a guest of the knock-out */
        p[2] = 0x3E692D05; p[3] = 0x64C;
        p[5] &= ~(3 << 28);
        if (!p[0x644 / 4]) { p[0x644 / 4] = 0xAA000151; p[0x648 / 4] = 0x69000151; }
        p[0] = ~p[0x644 / 4]; p[1] = ~p[0x648 / 4];
        books_old = i + 1;
        p[0x50 / 4] = (p[0x50 / 4] & ~31) | first_of(p[0x50 / 4] & 31);      /* his last car: the car, as in the records */
    }
    step = 0;
    if (roomy(name, p)) { *changed(i) = 1; pause = 300; return; }
    job = i;
    next();
}

static void go_on(s32 no_wait) {
    s32 r = 0, done = func_80043138(no_wait, 0, &r);
    if (!done) return;
    if (done < 0 || r) { stop(1); return; }
    if (job == SETTINGS_FILE) {
        if (step < READS) take();
        if (++step < READS + 4) { next(); return; }
    }
    stop(0);
}

/* Options and records, all the time: whatever changes there is saved, whoever changed it (the game marks an arcade
 * lap or an unlock, not an option nor a rally stage's record). 64 words a picture, a round every third of a second.
 * Left out: what the menus are choosing now (mode, cheats of this race) and the time spent racing. */
static void watch(void) {
    static u32 seen, run;
    static s32 at;
    u32 *p = (u32 *)0x8004C64C;
    s32 i;
    if (!at) { at = 9; run = p[6] ^ p[7] << 1 ^ (p[5] & 0x40007) ^ p[8] << 16; }
    for (i = 0; i < 64; i++) {
        run = (run << 5 | run >> 27) ^ p[at];
        if (++at < 0x139C / 4) continue;
        if (seen && seen != run) D_8004925D = 1;
        seen = run;
        at = 0;
        break;
    }
}

/* The race asks for two drawing areas of D_800490F0 bytes as it is loaded. The last pair of tracks (Kenya, United Kingdom) is so big that
 * against rivals nothing was left: six Pandas in the United Kingdom never came off the loading page. There 12,000 bytes less each: they were
 * never filled, not one dot changes. The two tracks are one championship: loaded once, so both or none.
 * A ninth track (group 2, race 2) asks for its own size, rivals or not. This file may be 7,168 bytes (tools/disco.py, NAMES_AT - ALWAYS). */
extern u32 D_800490F0, D_800504C0, D_800504C4;
#ifndef AREA                     /* a disc with a track that draws more asks for more: tools/disco.py --area=<bytes> */
#define AREA 108000
#endif
#ifdef MB8                       /* two players count as rivals, and two halves with their scenery want more than 96,000: what did not fit was written over the list of what to draw, and the race stood still for 1-10 s. On 8 MB there is room */
#define RIVALS 200000
#else
#define RIVALS 96000
#endif
#ifndef AREA9                    /* the same for a ninth track alone (group 2, race 2): the others keep their memory (tools/disco.py PLACES) */
#define AREA9 AREA
#endif

/* Opening a file stops the game for some 370 lines of the picture. The game marks both drivers' files as a race is loaded, for the dust on the tyres (GAME/800A71C8), and
 * the second one's turn came with the race already on. So while somebody drives, a driver's file waits for a lap done by a player; then, and out of the driving, all is saved. */
extern s32 D_800499E8;                       /* the program that runs: 4 = a race */
extern u8 D_800DA328;                        /* the race's phase: 5 countdown, 6 driving, 7 finished */
extern s32 D_800E93D4[];                     /* the race's clock when each car last finished a lap, one every 34: the players are the first two */
void saver(void) {
    static s32 saved;                        /* the laps after which no driver's file was left to save */
    /* idle: nobody drives. | and - instead of || and !=: 16 bytes less */
    s32 i, idle = D_800499E8 - 4 | D_800DA328 - 6, laps = D_800E93D4[0] + D_800E93D4[34];
    if (idle) saved = laps;
    { u32 w = D_800504C0 >> 30 == 2 ? D_800504C4 : 0; D_800490F0 = (w & 0x1003) == 0x1002 ? AREA9 : w & 0x4000 ? RIVALS : AREA; }     /* 0x4000: against rivals. 0x1000: an arcade race; without it a rally started after the ninth track kept group 2, race 2, asked for AREA9 and stopped on "loading" out of memory */
    watch();
    if (job >= 0) { go_on(1); return; }
    if (pause) { pause--; return; }
    if (D_8005A8CC || D_8005A8E0 >= 0) return;       /* the game is using the card */
    if (idle | laps - saved) for (i = 0; i < SETTINGS_FILE; i++) if (*changed(i)) { start(i); return; }
    saved = laps;
    if (reading == 1) {                      /* before the settings, which take two seconds: somebody may be waiting for it */
        job = BOOK;
        if (roomy(reading_file, 0)) { reading = 3; job = -1; } else next();
        return;
    }
    if (D_8004925D) start(SETTINGS_FILE);
}

void flush(void) { while (job >= 0) go_on(0); }

/* ---- records ---- */
u8 rec_new[4];

/* ---- the cars: the game's 21 and ours after them. The game asks these for a car's base model, file and name (tools/disco.py) ---- */
extern const s32 D_80049160[CARS];           /* car -> base model: how it drives */
extern const u8 *const D_800491CC[CARS];     /* car -> the name of its files */
extern const u8 D_80048958[];                /* "INVALID TEXT STRING" */
static const u8 our_column[] = { OUR_COLUMNS };
#define OURS ((s32)sizeof our_column)
s32 base_of(s32 car) { static const u8 ours[] = { OUR_BASES }; return car < CARS ? D_80049160[car] : ours[car - CARS]; }
const u8 *file_of(s32 car) { static const u8 ours[][4] = { OUR_FILES }; return car < CARS ? D_800491CC[car] : ours[car - CARS]; }
const u8 *our_name(s32 text) {               /* a text number the game does not have */
    static const char *const ours[] = { OUR_NAMES };
    u32 i = text - OUR_TEXT - CARS;
    return i < OURS ? (const u8 *)ours[i] : D_80048958;
}
s32 first_of(s32 car) {
    s32 i = 0;
    if (car >= CARS) return car;
    while (D_80049160[i] != D_80049160[car]) i++;
    return i;
}
s32 car_of(s32 record) {
    s32 i;
    for (i = 0; i < OURS; i++) if (our_column[i] == record) return CARS + i;
    return first_of(record);
}
s32 column_of(s32 record) { s32 car = car_of(record); return car < CARS ? car : our_column[car - CARS]; }
CarRec *rec_best(s32 track, s32 record) { return &RECS->r[track][column_of(record)]; }
s32 rec_car(u8 driver) { return first_of(func_8001EA1C(driver)); }

s32 skin_of(const u8 *key) {
    Name *n = name_find(key);
    return n && (RECS->yellow[n - NAMES->n] & 15) == 1;
}
s32 bike_of(const u8 *key) { Name *n = name_find(key); return n ? RECS->yellow[n - NAMES->n] >> 4 & 3 : 0; }
void skin_set(const u8 *key, s32 keep, s32 it) {      /* keep: the bits of the other car */
    Name *n = name_find(key);
    if (n) { RECS->yellow[n - NAMES->n] = (RECS->yellow[n - NAMES->n] & keep) | it; D_8004925D = 1; }
}

s32 offer(s32 track, u32 car, u32 time, const u8 *name, s32 automatic, u32 day) {
    CarRec *r;
    if (car >= ALL_CARS || time == 0 || time >= NO_TIME) return 0;
    r = rec_best(track, car);
    if (r->time && r->time <= time) return 0;
    r->time = time;
    r->automatic = automatic;
    (&RECS->day[0][0])[r - &RECS->r[0][0]] = day;
    r->name[0] = name[0]; r->name[1] = name[1]; r->name[2] = name[2];
    return 1;
}

/* What the game itself remembers (its one record a track, every loaded driver's own best) is also a car's record; driven who
 * knows when: a lap of now has had its day already, from rec_lap() (src/lap.c). */
void rec_sync(void) {
    s32 t, d;
    GameRec *g = func_8001CB90()->lap;
    for (t = 0; t < TRACKS; t++) {
        offer(t, g[t].car, g[t].time, g[t].name, g[t].automatic, 0);
        for (d = 0; d < 4; d++) {
            OwnRec *o = &D_8004E354[d].book.lap[t];
            if (o->set) offer(t, o->car, o->time, D_8004E354[d].name, o->automatic, 0);
        }
    }
}

/* the race's box: a driver's name at x, or as much before it as a wide name needs to end clear of the time at `end` */
s32 func_80019CAC(s32 font, const void *text);
extern const Col D_800D7214;
void named(const u8 *name, s32 x, s32 y, s32 end) {
    end -= func_80019CAC(0, name) + 4;
    ((Draw *)func_80019DF0)(0, name, end < x ? end : x, y, &D_800D7214, 0x21);
}
/* the page of the times: "player : name" is the name alone when it would reach the times beside it */
static const u8 *no_label(const u8 *text) {
    const u8 *label = func_80034044(0x9B), *t = text;
    while (*label == *t && *t) { label++; t++; }
    return *label == '%' && func_80019CAC(1, text) > D_80049A00->w * 140 / 640 ? t : text;
}

/* Every text of the pause and result pages passes here instead of the game's routine. The small line under a
 * larger one goes lower (it touched its letters) and has a soft shadow; the larger ones have none: it filled the gaps
 * between their letters with black. A place number stands in the middle of its little box. */
void placed(s32 font, const void *text, s32 x, s32 y, const Col *colour, s32 align) {
    static const Col shadow = { 0x10, 0x10, 0x28, 0xFF };
    Draw *draw = (Draw *)func_80019DF0;
    text = no_label(text);
    if (!font) {
        y += 3;
        draw(font, text, x + 1, y + 1, &shadow, align);
    } else if (align == 0x12) y += 2;
    draw(font, text, x, y, colour, align);
}

/* ---- names ---- */
s32 key_same(const u8 *a, const u8 *b) { return a[0] == b[0] && a[1] == b[1] && a[2] == b[2]; }

Name *name_find(const u8 *key) {
    Name *n = NAMES->n;
    s32 i;
    if (key[0]) for (i = 0; i < NAMED; i++, n++) if (key_same(n->key, key)) return n;
    return 0;
}

/* a name for these three letters: at most LONGEST, cut between two words if it can be */
void name_set(const u8 *key, const u8 *name) {
    Name *n = name_find(key);
    s32 i, cut = 0;
    if (!n) for (n = NAMES->n; n->key[0]; n++) if (n == &NAMES->n[NAMED - 1]) return;
    for (i = 0; i < 3; i++) n->key[i] = key[i];
    if (!name[0]) name = key;
    for (i = 0; i < LONGEST && name[i]; i++) { n->name[i] = name[i]; if (name[i] == ' ' && i) cut = i; }
    n->name[i == LONGEST && name[i] && cut ? cut : i] = 0;
}

/* Is this text three letters of a driver, kept by the game where it keeps names (drivers, records, the name it copies
 * on its stack for a heading)? Then the real name. Any other text of the game is left alone, whatever it says: a new
 * name while it is typed too ("mar" is not yet the "maria" there already is). */
const u8 *real_text(const u8 *t) {
    u32 a = (u32)t;
    Name *n;
    if (a - 0x8004C720 >= 0x12D4 && a != 0x8004E364 && a != 0x8004E9B0 && a != 0x8004EFFC && a != 0x8004F648 && a >> 10 != 0x1F800000 >> 10 && a != 0x800D71C0 && a != 0x800D71C4 && a != 0x800E14A0) return t;
    if (t[3]) return t;
    n = name_find(t);
    return n ? n->name : t;
}

u8 *real_copy(u8 *to, const u8 *from) {      /* the game's strcpy */
    u32 a = (u32)to;
    u8 *p = to;
    if (!to || !from) return to;
    if (a == 0x80054B6C || a == 0x8009ACF8) from = real_text(from);       /* only on its way to the screen */
    while ((*p++ = *from++)) ;
    return to;
}

/* The second paint of the Panda (called by the race program, tools/disco.py): piece 11 of the car's file, only the colours, over the first one just loaded; the heaviest file has
 * the race's own after it (12). */
extern s32 D_800DB050[];                     /* which car of the list is in each place */
extern u8 D_800D6E8C;
extern s32 D_800D6E90, D_800D6E94;
void func_80047508(void);
void func_80028448(s32);
void func_80036570(void *picture, s32);
void func_80036708(s32, s32, s32);
extern s32 driver;                           /* src/who.c */
void *paint_of(s32 car, const u8 *key, s32 race);      /* src/moto_porta.c */
void painted(s32 slot) {
    void *colours = paint_of(D_800DB050[slot], func_8001E2B4(driver), 1);
    if (colours) {
        if (D_800D6E8C) func_80036708(1, D_800D6E90 << 6, D_800D6E94 << 8);
        func_80036570(colours, 0x400);
        func_80028448(0);
    }
    func_80047508();
}

/* The game's own routines for texts start with a jump to these (menu_start): the text goes through real_text(), then the
 * two instructions the jump took the place of, then back. */
#define STR_(x) #x
#define STR(x) STR_(x)
__asm__(
    ".set noreorder\n.set noat\n"
    ".macro through name, reg\n"
    ".globl \\name\n\\name:\n"
    "addiu $sp, $sp, -40\n sw $ra, 32($sp)\n sw $a0, 16($sp)\n sw $a1, 20($sp)\n sw $a2, 24($sp)\n sw $a3, 28($sp)\n"
    "jal real_text\n move $a0, \\reg\n"
    "lw $ra, 32($sp)\n lw $a0, 16($sp)\n lw $a1, 20($sp)\n lw $a2, 24($sp)\n lw $a3, 28($sp)\n addiu $sp, $sp, 40\n"
    "move \\reg, $v0\n"
    ".endm\n"
    ".equ stack, " STR(CARD) " + 0xA00 - 24 - 0x80200000\n"          /* where roomy() keeps the game's: under it, the new one */
    "through hook_text, $a1\n .word 0x8fb80010, 0x8fb90014\n j func_80019DF8\n nop\n"
    "through hook_width, $a1\n .word 0x24080018, 0x00880018\n j func_80019CB4\n nop\n"
    /* putting together: only on its way to the screen (the shared buffer); a name the game keeps stays three letters, its room is
     * no larger (the best driver of the session: a long one wrote over the clock's counters after it) */
    ".globl hook_print\nhook_print:\n lui $t8, 0x8005\n addiu $t8, $t8, 0x4B6C\n subu $t8, $a0, $t8\n sltiu $t8, $t8, 0x100\n beqz $t8, 1f\n nop\n"
    "addiu $sp, $sp, -40\n sw $ra, 32($sp)\n sw $a0, 16($sp)\n sw $a2, 24($sp)\n sw $a3, 28($sp)\n jal real_text\n move $a0, $a1\n"
    "lw $a0, 24($sp)\n jal real_text\n sw $v0, 20($sp)\n lw $a0, 28($sp)\n jal real_text\n sw $v0, 24($sp)\n move $a3, $v0\n"
    "lw $ra, 32($sp)\n lw $a0, 16($sp)\n lw $a1, 20($sp)\n lw $a2, 24($sp)\n addiu $sp, $sp, 40\n"
    "1: .word 0xafa50004, 0xafa60008\n j func_800264A8\n nop\n"
    ".globl roomy\nroomy:\n lui $t0, 0x8020\n sw $sp, stack+16($t0)\n sw $ra, stack+20($t0)\n"
    "jal open_file\n addiu $sp, $t0, stack\n lw $ra, 20($sp)\n lw $sp, 16($sp)\n jr $ra\n nop\n"
    ".set reorder\n.set at\n");
