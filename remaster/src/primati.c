/* primati.c — the records by car, track and driver: in memory, and in each driver's own file on the card (primati.h). At the end
 * of the menus' program (tools/disco.py --record, only with --mb8): it stays in memory in the race too, above what a race uses. The menus' file is read again
 * at every return to them, so nothing here may be written: all that changes is in PRIM. Called by src/cancello_primati.c, with 8 MB only. */
#include "primati.h"
s32 func_8001CDEC(void);                     /* the demo that plays itself */
extern u32 D_800504C4;                       /* the race's settings: 0x1000 = arcade, time trial too */
extern s8 D_800DA328[2][8];                  /* each player: byte 0 = the phase he is in (SLUS/800343F4) */
extern s32 D_800DA3DC;                       /* the race's clock, hundredths */
extern u32 D_800E8920;                       /* the race's program: its call of gate_lap. In the menus something else is there */
extern u32 D_8004D9E8;                       /* the time played, in the settings: the game adds a race's when it is over, and does not say it changed */
extern u32 flush_call;                       /* src/resident.c card_free(): its call of flush() */
extern u8 lap_gate[];
extern u32 D_800B4CD0;                       /* the race's program: its call of the box of times, src/panel.c */
extern u32 D_8008FCD0, D_8008FD2C;           /* and those that write a message in the middle: its shadow, its words */
void panel(void); void riquadro(s32 p, Rect *at); void message(void); void mode_tick(void);      /* src/modo.c */
u8 func_8006E7E0(void);                      /* whose view the first one is: more than one drive in turns */
#define CALL(to) (3 << 26 | ((u32)(to) & 0xFFFFFFF) >> 2)
#define DRIVING 6
#define GUEST(name) (*(u32 *)((name) + 4) >> 21 & 1)      /* of the knock-out: he has no file */

void func_80019B4C(void *to, const void *from, s32 size);
void EnterCriticalSection(void); void FlushCache(void); void ExitCriticalSection(void);
__attribute__((noinline)) static void code_new(void) { EnterCriticalSection(); FlushCache(); ExitCriticalSection(); }      /* orders were written: the console forgets the ones it has read */
/* the console's memory card library, as src/always.c uses it */
void func_800429B8(void);                                            /* close */
void func_80042C64(const void *from, s32 at, s32 size);              /* write */
void func_800429FC(void *to, s32 at, s32 size);                      /* read */
s32 func_80043138(s32 no_wait, s32 *what, s32 *result);              /* is it done? */
void func_80042520(s32 card);                                        /* a card that was changed: take it as it is now */
s32 roomy(const u8 *file, u32 *data);
s32 func_80043254(s32 card, const u8 *file, s32 blocks);             /* makes a file: only its line in the card's list, at once */
s32 func_80042830(s32 card, const u8 *file, s32 how); u16 func_8003EB58(u8 letter); void *func_80043520(void *to, const void *from, s32 size);
extern u8 D_8004E350[];                      /* a driver of the four has something to save */
extern u8 D_8005A644[], D_8005A3A4[];        /* the first block of a file: its icon is there since the game started; the title as the card wants it */
extern volatile s32 D_8005A8CC;              /* what it is doing */
extern s32 D_8005A8E0;                       /* its open file, or -1 */
extern s32 D_8005A8C0;                       /* how its last work ended */
extern u32 D_8004BC84, D_80057ECC;           /* the buttons, as the menus are given them and as they are read */
#define NEW_CARD 3
#define NOBODYS (DRIVERS + 2)                /* two jobs */
#define MAKER (DRIVERS + 3)

static Prim *ready(void) {
    u32 *p = (u32 *)PRIM;
    if (*p != P_MAGIC) {
        while (p < PRIM->stack) *p++ = 0;    /* not the stack: this runs on it */
        ASK->state = NOTHING;
        for (p = (u32 *)HUNT; p < (u32 *)(HUNT + 1); p++) *p = 0;
        PRIM->magic = P_MAGIC;
    }
    return PRIM;
}

/* his place; add = make one if he has none. 0 = nobody, or no room */
static Block *of(const u8 *key, s32 add) {
    Block *b = ready()->d;
    s32 i;
    if (key && key[0]) for (i = 0; i < MET; i++, b++) {
        if (!b->magic) {
            if (!add) return 0;
            b->magic = P_MAGIC;
            for (i = 0; i < 3; i++) b->key[i] = key[i];
            return b;
        }
        if (b->key[0] == key[0] && b->key[1] == key[1] && b->key[2] == key[2]) return b;
    }
    return 0;
}

/* a player's place, made if need be */
static Block *player(s32 driver) {
    u8 *name = func_8001E2B4(driver);
    return name && !GUEST(name) ? of(name, 1) : 0;
}

/* ---- the ninth track's best by car: in the settings file, in the free bytes of our table (its sum covers them) ---- */
#define NINTH ((Ninth *)RECS->pad)
static u32 letter(u8 c) { return c >= 'a' && c <= 'z' ? c - 'a' : c >= 'A' && c <= 'Z' ? c - 'A' : c == ' ' ? 26 : c == '.' ? 27 : c ? 29 : 28; }
static u8 letter_of(u32 k) { return k < 26 ? 'a' + k : k == 26 ? ' ' : k == 27 ? '.' : k == 29 ? '?' : 0; }
static void ninth(s32 car, u32 time, u32 automatic, const u8 *name) {
    Ninth *n = &NINTH[car];
    if (car >= P_NINTH || !time || time >= NO_TIME || ((n->time & 0x7FFF) && (n->time & 0x7FFF) <= time)) return;
    n->time = time | automatic << 15;
    n->name = letter(name[0]) | letter(name[1]) << 5 | letter(name[2]) << 10;
    D_8004925D = 1;
}
/* src/always.c, before it writes the settings, reads the card's and keeps the best of the two, but not of these bytes (it is full). What it has read lies on
 * CARD for some pictures: they are taken from there. A saved moment taken up again would else put the ninth track of its day over a newer one. */
static void ninth_of_card(void) {
    CarRecs *c = (CarRecs *)CARD;
    Ninth *n = (Ninth *)c->pad;
    const u16 *p = (const u16 *)c->r;
    u32 s = MAGIC;
    s32 i;
    if (c->magic != MAGIC || c->sum == ready()->ninth_seen) return;
    for (i = 0; i < (s32)(sizeof(CarRecs) - 8) / 2; i++) s = (s << 5 | s >> 27) ^ (p + i >= (u16 *)&c->today ? 0 : p[i]);      /* the day is never in the sum */
    if (s != c->sum) return;                 /* not all of it is there yet */
    PRIM->ninth_seen = s;
    PRIM->shown_of = OTHERS;
    for (i = 0; i < P_NINTH; i++, n++) {
        u8 name[3] = { letter_of(n->name & 31), letter_of(n->name >> 5 & 31), letter_of(n->name >> 10 & 31) };
        ninth(i, n->time & 0x7FFF, n->time >> 15, name);
    }
}

/* ---- a lap ---- */
static s32 better(Pair *p, u32 time, u32 day) {      /* at a tie the one who was there stays */
    if (!time || time >= NO_TIME || (p->time && p->time <= time)) return 0;
    p->time = time;
    p->day = day;
    return 1;
}

static void back_better(u16 *was, u32 v) {   /* v: time and gearbox, as they lie there */
    u32 time = v & 0x7FFF;
    if (time && time < NO_TIME && (!*was || (*was & 0x7FFF) > time)) *was = v;
}

#include "ancora.c"
#include "giri.h"
#include "fantasma.h"

/* a lap is done: after rec_lap() (src/lap.c), which has put it among the cars' records of the first eight tracks. On the game's own stack, 1 KB and nearly
 * full: few calls, small frames */
__attribute__((noinline)) static void lap(s32 driver) {
    s32 track = P_TRACK, car = rec_car(driver);
    u32 time = func_8001EF04(driver)[8], now = today(RECS->today) & 0x7FFF, day = now | func_8001EA9C(driver) << 15;
    Block *b;
    if ((u32)track >= P_TRACKS || func_8001CDEC()) return;
    car = P_CAR(car);
    if ((u32)car >= P_CARS) return;
    b = player(driver);
    if (b) {
        Pair *p = &b->p[track][car];
        if (p->laps < 0xFFFF) p->laps++;
        p->last = now;
        if (WAY) back_better(&BACKS(b, track)[car], time | day >> 15 << 15); else better(p, time, day);
        PRIM->more[b - PRIM->d] = 1;
    }
    if (track == TRACKS && !WAY) ninth(car, time, day >> 15, func_8001E2B4(driver));
    PRIM->shown_of = A_LAP;
    hunt_lap(track, car, time);
}

s32 rec_lap(s32 car, s32 driver);
/* a driver's own best and the best of the day, the game's own: in the place of 8002215C and 80023428 in GAME/800E8664 */
s32 func_8002215C(s32 driver); s32 func_80023428(s32 car, s32 driver);
s32 own_best(s32 driver) { return WAY ? 0 : func_8002215C(driver); }
s32 day_best(s32 car, s32 driver) { return WAY ? 0 : func_80023428(car, driver); }
s32 prim_lapped(s32 car, s32 driver) {       /* in the place of rec_lap() */
    s32 mine;
    if (HUNT->watch) return 0;               /* a record looked at: not a lap of anybody's. The one door: the game's records, ours and the laps counted come after it */
    mine = WAY ? 0 : rec_lap(car, driver);   /* backwards: the game's own records and the table by car are those of the track as it is */
    lap(driver);
    return mine;
}

/* once a picture, in the place of saver(): this first, on a stack of its own (the game's is 1 KB and nearly full), then saver() with the stack as it was */
#define STR_(x) #x
#define STR(x) STR_(x)
__asm__(".text\n.set push\n.set noreorder\n.set noat\n.globl prim_saver\nprim_saver:\n lui $8, (" STR(PRIM_STACK) ") >> 16\n ori $8, $8, (" STR(PRIM_STACK) ") & 0xFFFF\n sw $29, -8($8)\n sw $31, -4($8)\n"
        " jal prim_tick\n addiu $29, $8, -24\n lw $31, 20($29)\n lw $29, 16($29)\n j saver\n nop\n.set pop");

/* the time driven, lap finished or not. The clock starts at the go and stands still in a pause. -> somebody is driving */
static s32 clock(void) {
    s32 i, more = D_800DA3DC - PRIM->clock, driving = 0;
    PRIM->clock = D_800DA3DC;
    if (func_8001CDEC() || HUNT->watch) return 1;
    for (i = 0; i < D_80050584.players && i < 2; i++) {
        Block *b;
        if (D_800DA328[i][0] != DRIVING) continue;
        driving = 1;
        if (more <= 0 || more > 100 || !(b = player(i))) continue;
        b->played += more;
        if (D_800504C4 & 0x1000 && (u32)P_TRACK < P_TRACKS) {      /* arcade: a rally keeps the old numbers there */
            s32 car = rec_car(i);
            car = P_CAR(car);
            if ((u32)car < P_CARS) b->p[P_TRACK][car].driven += more;
        }
    }
    return driving;
}

/* ---- the card ---- */
static u32 sum(const Block *b) {
    const u32 *p = (const u32 *)b;
    u32 s = P_MAGIC, i;
    for (i = 0; i < sizeof(Block) / 4; i++) if (p + i != &b->sum) s = (s << 5 | s >> 27) ^ p[i];
    return s;
}
static s32 same(const u8 *a, const u8 *b, s32 n) { while (n--) if (a[n] != b[n]) return 0; return 1; }

/* a copy as it was read: 1 good, 0 not, -1 whole, but of a disc newer than this one */
static s32 good(const Block *c, const u8 *file, const u8 *key) {
    if (c->magic != P_MAGIC || c->sum != sum(c)) return 0;
    if (c->version != P_VERSION) return -1;
    return c->tracks == P_TRACKS && c->cars == P_CARS && same(c->file, file, 8) && same(c->key, key, 3);
}

static void lend(Block *b, const Block *c) {
    s32 t, k;
    for (t = 0; t < P_TRACKS; t++) for (k = 0; k < P_REAL; k++) back_better(&BACKS(b, t)[k], BACKS(c, t)[k]);
}
void prim_lend(const Block *c) { Block *b = c->magic == P_MAGIC ? of(c->key, 1) : 0; if (b) lend(b, c); }

/* the card's copy and what was done since the last time the two were one (b - was) */
static void join(Block *b, Block *was, const Block *c) {
    s32 i;
    Pair *m = b->p[0], *w = was->p[0];
    const Pair *r = c->p[0];
    b->played += c->played - was->played;
    lend(b, c);
    for (i = 0; i < P_TRACKS * P_CARS; i++, m++, w++, r++) {
        u32 laps = m->laps - w->laps + r->laps;
        if (i % P_CARS >= P_REAL) continue;
        m->laps = laps > 0xFFFF ? 0xFFFF : laps;
        m->driven += r->driven - w->driven;
        if (r->last > m->last) m->last = r->last;
        if (r->time && (!m->time || r->time <= m->time)) { m->time = r->time; m->day = r->day; }
    }
}

/* what was there before these records: his own best of every track, and the cars' records with his letters. At every reading: the old numbers go on being
 * written by a disc without these */
static void old(Block *b, Profile *f) {
    s32 t, k, car;
    for (t = 0; t < TRACKS; t++) for (k = 0; k < CARS; k++) {
        CarRec *r = &RECS->r[t][k];
        if (column_of(k) != k || !key_same(r->name, b->key)) continue;
        car = car_of(k);
        better(&b->p[t][P_CAR(car)], r->time, (RECS->day[t][k] & 0x7FFF) | r->automatic << 15);
    }
    for (t = 0; t < P_TRACKS; t++) {
        OwnRec *o = &f->book.lap[t];
        if (!o->set) continue;
        car = car_of(o->car);
        better(&b->p[t][P_CAR(car)], o->time, o->automatic << 15);
    }
    for (k = 0; k < P_CARS; k++) ninth(k, b->p[TRACKS][k].time, b->p[TRACKS][k].day >> 15, b->key);
}

enum { HEAD_, COPIES, WRITE, TAKE, MAKE, THEIR_OLD, THEIRS };
static void done(s32 bad) {
    Prim *m = PRIM;
    func_800429B8();
    m->job = 0;
    if (bad) { m->pause = 120; m->slot++; }
}

static Block *newer(const s32 *g) {          /* of the two copies as good() judged them; 0 = none */
    Prim *m = PRIM;
    if (g[0] && (!g[1] || (s32)(m->in[0].seq - m->in[1].seq) > 0)) return &m->in[0];
    return g[1] ? &m->in[1] : 0;
}

/* for a page: the file of a driver who may not be in memory. Nothing of it stays here */
static void theirs(s32 bad) {
    Prim *m = PRIM;
    Block *c;
    s32 i, g[2];
    func_800429B8();
    m->job = 0;
    if (ASK->state != ASKED) return;
    for (i = 0; i < 2; i++) g[i] = bad ? 0 : good(&m->in[i], ASK->file + 12, ASK->key);
    c = g[0] < 0 || g[1] < 0 ? 0 : newer(g);
    if (c) func_80019B4C(ASK->to, c, sizeof(Block)); else ASK->to->magic = 0;
    ASK->state = bad ? NOT_GIVEN : GIVEN;
}

/* the two copies are here: together with the memory, and what comes out on the other one. 0 = nothing to write */
static s32 bring(Block *b, s32 k, Profile *f, const u8 *file) {
    Prim *m = PRIM;
    Block *out = &m->out, *c;
    s32 i, g[2];
    for (i = 0; i < 2; i++) g[i] = good(&m->in[i], file, b->key);
    m->state[k] = 1;
    m->shown_of = OTHERS;
    m->more[k] = 0;
    if (g[0] < 0 || g[1] < 0) { m->state[k] = 2; return 0; }
    c = newer(g);
    m->to = c == &m->in[0];                  /* never over the good one */
    if (c) join(b, &m->was[k], c);           /* none: all that is in memory stays */
    old(b, f);
    b->version = P_VERSION; b->tracks = P_TRACKS; b->cars = P_CARS;
    for (i = 0; i < 8; i++) b->file[i] = file[i];
    b->seq = c ? c->seq : 0;
    if (c) {
        b->sum = c->sum;
        if (same((u8 *)b, (u8 *)c, sizeof(Block))) { func_80019B4C(&m->was[k], b, sizeof(Block)); return 0; }
    }
    b->seq++;
    b->sum = sum(b);
    func_80019B4C(out, b, sizeof(Block));
    return 1;
}

/* A new driver's file, as SLUS/8003EDB4 and src/always.c start() make it. The game stood still for four seconds, just after the name. The 8 KB are written while the menus go on; the line in the
 * card's list cannot be: the console does it at one go, and it takes nearly two seconds. So he waits (HUNT->held, and src/always.c is not told) until nobody has touched a button for a second, or
 * the menus close and the screen is black. He is copied to NEW_FILE at once: by then somebody else may be in his place */
#define NOBODY_PLAYS 60
#define HIS ((Profile *)(NEW_FILE + 0x200))
static void hold(s32 slot) {                 /* the name of the file lies where its first block will be */
    func_80019B4C((void *)NEW_FILE, driver_file[slot], 24);
    func_80019B4C(HIS, &D_8004E354[slot], sizeof(Profile));
    HUNT->held = slot + 1;
}
static s32 make(s32 slot) {                  /* 1 = it is being written */
    static const u8 title[] = "CMR2 Driver";
    u8 file[24], *to = D_8005A3A4;
    u32 *p = (u32 *)HIS;
    s32 i;
    HUNT->held = 0;
    if (same(D_8004E354[slot].name, HIS->name, 3)) { hold(slot); HUNT->held = 0; D_8004E350[slot] = 1; }      /* what he chose meanwhile; and src/always.c goes on from here */
    func_80019B4C(file, (void *)NEW_FILE, 24);
    if (func_80043254(0, file, 1) || func_80042830(0, file, 1)) return 0;
    D_8005A644[0] = 'S'; D_8005A644[1] = 'C'; D_8005A644[2] = 0x11; D_8005A644[3] = 1;
    for (i = 0; title[i]; i++) { u32 c = func_8003EB58(title[i]); if (c) { *to++ = c >> 8; *to++ = c; } }
    *to = 0;
    func_80043520(D_8005A644 + 4, D_8005A3A4, 0x40);
    func_80019B4C((void *)NEW_FILE, D_8005A644, 0x200);
    p[2] = 0x3E692D05; p[3] = 0x64C; p[5] &= ~(3 << 28);
    if (!p[0x644 / 4]) { p[0x644 / 4] = 0xAA000151; p[0x648 / 4] = 0x69000151; }
    p[0] = ~p[0x644 / 4]; p[1] = ~p[0x648 / 4];
    func_80019B00(p + sizeof(Profile) / 4, 0, 0x1E00 - sizeof(Profile));
    func_80042C64((void *)NEW_FILE, 0, 0x2000);
    return 1;
}

static s32 listed(const u8 *name) {          /* is he on the card? To ask the card for a file that is not there takes half a second, all of it standing still */
    s32 i;
    for (i = 0; i < D_8004FDFC[0]; i++) if (key_same(D_8004FC94[0][i].name, name)) return 1;
    return 0;
}

static void card(s32 driving, s32 wait) {
    Prim *m = PRIM;
    s32 race = D_800E8920 == CALL(lap_gate);
    s32 i, k, r = 0, is;
    if (HUNT->held && same(D_8004E354[HUNT->held - 1].name, HIS->name, 3)) D_8004E350[HUNT->held - 1] = 0;
    if (m->job) {
        Block *b = &m->d[k = m->job - 1];
        is = func_80043138(!wait, 0, &r);
        if (!is) return;
        if (m->step == TAKE) { m->job = D_8005A8C0 = 0; HUNT->moved = 1; G->part = 0; return; }      /* it says NEW_CARD once more even when all is well; the pause of what failed goes on */
        if (m->job == GHOSTS) { if (m->step >= G_TWO) two_said(is < 0 ? 1 : r); else ghost_card(is < 0 || r); return; }
        if (m->job == NOBODYS) { func_800429B8(); m->job = 0; return; }      /* the page that asked is gone */
        if (m->step == THEIR_OLD && is > 0 && !r && ASK->state == ASKED) {
            Profile *f = (Profile *)m->in;       /* his best on the ninth track from before these records: the table by car has it only once he has raced, see old() */
            OwnRec *o = &f->book.lap[TRACKS];
            if (same(f->name, ASK->key, 3) && o->set) { i = car_of(o->car); ninth(P_CAR(i), o->time, o->automatic, f->name); }
            m->step = THEIRS;
            func_800429FC(m->in, P_CARD, sizeof m->in);
            return;
        }
        if (m->job == MAKER) { done(0); m->pause = 60; HUNT->moved = 1; return; }      /* the pages read the list again */
        if (m->step >= THEIR_OLD) { theirs(is < 0 || r); return; }
        if (is < 0 || r) { if (m->step == WRITE) m->more[k] = 1; done(1); return; }
        if (m->step == HEAD_) {              /* is it really his? the file's name is made by the menus */
            if (!same((u8 *)m->in + 0x10, b->key, 3)) { done(1); return; }
            m->step = COPIES;
            func_800429FC(m->in, P_CARD, sizeof m->in);
        } else if (m->step == COPIES) {
            Profile *f = &D_8004E354[m->slot & 3];
            if (!same(f->name, b->key, 3) || !bring(b, k, f, driver_file[m->slot & 3] + 12)) { done(0); return; }
            m->step = WRITE;
            func_80042C64(&m->out, P_CARD + m->to * sizeof(Block), sizeof(Block));
        } else {
            func_80019B4C(&m->was[k], &m->out, sizeof(Block));
            done(0);
        }
        return;
    }
    if (wait) return;
    /* An emulator that takes up a saved moment says the card was changed: every reading, ours and src/always.c's, then fails for ever, because a file still
     * opens and nobody takes the new card. Here, for both. */
    if (D_8005A8C0 == NEW_CARD && !D_8005A8CC && D_8005A8E0 < 0) {
        m->job = 1;
        m->step = TAKE;
        func_80042520(0);
        return;
    }
    if (HUNT->held && !D_8005A8CC && D_8005A8E0 < 0 && HUNT->quiet >= NOBODY_PLAYS) {
        if (make(HUNT->held - 1)) { m->job = MAKER; m->step = MAKE; }
        return;
    }
    if (!race && !HUNT->held && ghost_to_make() && !D_8005A8CC && D_8005A8E0 < 0 && HUNT->quiet >= NOBODY_PLAYS) { ghost_make(0, G_BLOCKS); return; }
    if (!race && !HUNT->held && G->magic == G_MAGIC && G->file && !G->two && !D_8005A8CC && D_8005A8E0 < 0 && HUNT->quiet >= NOBODY_PLAYS) { two_find(); return; }
    if (m->pause) { m->pause--; return; }
    if (D_8005A8CC || D_8005A8E0 >= 0) return;       /* the game, or src/always.c, is using it */
    i = ghost_wants(race);                   /* before the drivers' files: the countdown is all the time there is */
    if (i >= 0) { ghost_begin(G_READ, i); return; }
    for (i = 0; i < 4; i++, m->slot++) {
        s32 slot = m->slot & 3;
        u8 *name = D_8004E354[slot].name;
        Block *b;
        if (!name[0] || GUEST(name) || !driver_file[slot][0] || !(b = of(name, 1))) continue;
        k = b - m->d;
        if (m->state[k] == 2) continue;      /* a newer disc's: read by nobody here, written by nobody */
        if (m->state[k] ? !m->more[k] && (driving || b->played == m->was[k].played) : driving) continue;
        if (HUNT->held == slot + 1 && same(name, HIS->name, 3)) continue;
        if (!m->state[k] && D_8004E350[slot] && !listed(name)) { D_8004E350[slot] = 0; hold(slot); return; }
        if (roomy(driver_file[slot], 0)) { m->pause = 300; m->slot++; return; }
        m->job = k + 1;
        m->step = HEAD_;
        func_800429FC(m->in, 0x200, 0x80);
        return;
    }
    if (ASK->state == ASKED && !driving) {   /* last: what the card has is then the newest */
        if (roomy(ASK->file, 0)) { ASK->state = NOT_GIVEN; return; }
        m->job = DRIVERS + 1;
        m->step = THEIR_OLD;
        func_800429FC(m->in, 0x200, P_CARD - 0x200);
        return;
    }
    if (!G->idle || (G->fresh && !ghost_waits()) || (G->also == 2 && G->two == 1)) return;      /* the second card first: OUT2 is then free for the lap that is beaten on the first */
    if (G->second && G->two == 1) ghost_begin(G_SAVE, G->second - 1);
    else if (G->saving && G->file == 1) ghost_begin(G_SAVE, G->saving - 1 >> 8);
}

static void finish(void) { while (ready()->job) card(1, 1); }
void prim_flush(void) { finish(); flush(); }      /* in the place of flush() where the game wants the card for itself */
/* a file is a second of the card: whoever leaves the menus does not wait for it. What is being read goes on into in[], and is nobody's: never the answer to the next question */
void prim_saver(void);
void prim_ask_end(void) {
    s32 i;
    if (ready()->job == DRIVERS + 1) PRIM->job = NOBODYS;
    ASK->state = NOTHING;
    for (i = 0; (HUNT->held || ghost_to_make()) && i < 0x100000; i++) { HUNT->quiet = NOBODY_PLAYS; prim_saver(); }      /* on its own stack; whatever is on the card comes first */
}

/* the three rows of the race's box, for src/riquadro.c: here, on a stack of its own, and only when something has changed, because prim_global() is long */
static void show(void) {
    Prim *m = PRIM;
    s32 p, i, track = P_TRACK, first = func_8006E7E0(), players = D_80050584.players > 1 ? 2 : 1;
    u32 way = WAY, of = RECS->sum ^ track ^ way, lapped = m->shown_of == A_LAP;
    if ((u32)track >= P_TRACKS) return;
    for (p = 0; p < players; p++) {
        u8 *name = func_8001E2B4(first + p);
        of = (of << 5 | of >> 27) ^ rec_car(first + p);
        if (name) for (i = 0; i < 3; i++) of = (of << 7 | of >> 25) ^ name[i];
    }
    of |= 0x80000000;                        /* never one of the reasons */
    if (of == m->shown_of) return;
    if (!lapped) rec_sync();                 /* as src/panel.c does: what the game itself remembers */
    m->shown_of = of;
    for (p = 0; p < players; p++) {
        u8 *name = func_8001E2B4(first + p);
        s32 car = rec_car(first + p);
        car = P_CAR(car);
        for (i = 0; i < 3; i++) {
            Shown *w = &m->shown[p][i];
            Best b = { 0 };
            s32 k;
            if (i == 0) prim_global(track, &b);
            else if (i == 1) prim_car(track, car | way, &b);
            else if (name && (b.time = prim_personal(name, track, car | way))) for (k = 0; k < 3; k++) b.name[k] = name[k];
            w->fresh = lapped ? b.time != w->time : w->fresh && b.time == w->time;
            w->time = b.time;
            for (k = 0; k < 4; k++) w->name[k] = b.name[k];
        }
    }
}

void prim_tick(void) {
    s32 race = D_800E8920 == CALL(lap_gate), driving = 0;
    Prim *m = ready();
    HUNT->dice = HUNT->dice * 1103515245 + 12345;
    if (D_8004BC84 | D_80057ECC) HUNT->quiet = 0; else if (HUNT->quiet < 255) HUNT->quiet++;
    mode_tick();
    shelf_hooks();
    if (race) ghost_hooks();
    if (HUNT->on || HUNT->watch) hunt_tick(race);
    if (race && D_800DA328[0][0] == 5) shelf_tick();
    if (flush_call != CALL(prim_flush)) {
        flush_call = CALL(prim_flush);
        code_new();
    }
    if (race && D_800B4CD0 == CALL(panel)) {  /* from here, so that with 2 MB nobody does it and the box is the old one */
        D_800B4CD0 = CALL(race_box);
        if (D_8008FCD0 == CALL(func_80019DF0) && D_8008FD2C == CALL(func_80019DF0)) D_8008FCD0 = D_8008FD2C = CALL(message);
        code_new();
    }
    if (race) { driving = clock(); m->raced = 1; }
    else if (m->raced && m->total != D_8004D9E8) { m->raced = 0; if (HUNT->watch) D_8004D9E8 = m->total; else D_8004925D = 1; }      /* back in the menus: what was played is saved now, not at the next race */
    if (!m->raced || !m->total) m->total = D_8004D9E8;
    ninth_of_card();
    ghost_tick(race);
    card(driving, 0);
    if (race) show(); else m->shown_of = NOT_RACING;
}

/* ---- to read ---- */
Pair *prim_pair(const u8 *driver, s32 track, s32 car) {
    Block *b = of(driver, 0);
    return b && (u32)track < P_TRACKS && (u32)car < P_CARS ? &b->p[track][car] : 0;
}
s32 prim_personal(const u8 *driver, s32 track, s32 car) {
    Pair *p;
    if (car & P_BACK) { p = prim_pair(driver, track, P_REAL); return p ? ((u16 *)p)[car & P_BACK - 1] & 0x7FFF : 0; }
    p = prim_pair(driver, track, car);
    return p ? p->time : 0;
}
s32 prim_laps(const u8 *driver, s32 track, s32 car) { Pair *p = prim_pair(driver, track, car); return p ? p->laps : 0; }
u32 prim_time(const u8 *driver, s32 track, s32 car) { Pair *p = prim_pair(driver, track, car); return p ? p->driven : 0; }

/* all the laps of a car (track -1) or on a track (car -1). Those from before these records are known only by car and by track, never by both: the old count
 * goes on counting, so the larger of the two; the ninth track was never in the old one */
s32 prim_block_laps(const Block *b, const u8 *driver, s32 track, s32 car) {
    s32 i, k, new = 0, was = 0;
    if (track < 0 && car >= P_REAL) return 0;
    if (b) for (i = 0; i < (track < 0 ? TRACKS : P_REAL); i++) new += track < 0 ? b->p[i][car].laps : b->p[track][i].laps;
    if (track == TRACKS) return new;
    for (i = 0; i < DRIVERS; i++) if (driver[0] && key_same(RECS->laps[i].name, driver)) {
        if (track >= 0) was = RECS->laps[i].track[track];
        else for (k = 0; k < CARS; k++) { s32 c = car_of(k); if (column_of(k) == k && P_CAR(c) == car) was += RECS->laps[i].car[k]; }
        break;
    }
    if (was > new) new = was;
    return track < 0 && b ? new + b->p[TRACKS][car].laps : new;
}
s32 prim_all_laps(const u8 *driver, s32 track, s32 car) { return prim_block_laps(of(driver, 0), driver, track, car); }

s32 prim_car(s32 track, s32 car, Best *to) {
    s32 i;
    *to = (Best){ 0 };
    if (car & P_BACK) {                      /* the drivers' files are all there is: who is deleted takes his with him */
        Block *b = PRIM->d;
        u16 v = 0;
        if ((car &= P_BACK - 1) < P_REAL) for (i = 0; i < MET && b->magic; i++, b++) if (back_better(&v, BACKS(b, track)[car]), v != to->day) {
            to->day = v;
            for (s32 k = 0; k < 3; k++) to->name[k] = b->key[k];
        }
        to->time = v & 0x7FFF; to->day = v & 0x8000;
        return to->time;
    }
    if (track == TRACKS && (u32)car < P_NINTH) {
        Ninth *n = &NINTH[car];
        Pair *p;
        to->time = n->time & 0x7FFF;
        if (!to->time) return 0;
        for (i = 0; i < 3; i++) to->name[i] = letter_of(n->name >> 5 * i & 31);
        p = prim_pair(to->name, TRACKS, car);        /* the day is in his own file: known if he is in memory */
        to->day = p && p->time == to->time ? p->day : n->time & 0x8000;
    } else if ((u32)track < TRACKS) for (i = 0; i < ALL_CARS; i++) if (P_CAR(i) == car) {
        CarRec *r = rec_best(track, i);
        to->time = r->time;
        to->day = ((&RECS->day[0][0])[r - &RECS->r[0][0]] & 0x7FFF) | r->automatic << 15;
        for (i = 0; i < 3; i++) to->name[i] = r->name[i];
        break;
    }
    return to->time;
}

s32 prim_global(s32 track, Best *to) {
    Best b;
    s32 car, best = -1;
    GameRec *g = &func_8001CB90()->lap[track];
    *to = (Best){ 0 };
    if ((u32)track >= P_TRACKS) return -1;
    for (car = 0; car < P_REAL; car++) if (prim_car(track, car | WAY, &b) && (!to->time || b.time < to->time)) { *to = b; best = car; }
    if (!WAY && g->time && g->time < NO_TIME && (!to->time || g->time < to->time)) {      /* the game's own, from before there was a table */
        to->time = g->time;
        to->day = g->automatic << 15;
        for (car = 0; car < 3; car++) to->name[car] = g->name[car];
        best = car_of(g->car);
        best = P_CAR(best);
    }
    return best;
}
