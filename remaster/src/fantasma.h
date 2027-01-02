/* fantasma.h — part of primati.c: the ghost. The game's own kept the buttons and drove the lap again: somewhere else after a second race, a metre away at best. Ours is where the
 * car was: at every step of the race the driver's place and directions are written, counted in steps from the line, and the ghost is put where the best lap was at that step. The game's car for the ghost
 * stays, grey, loaded with the race: only its driving is taken away (its physics skips a car with `still`).
 * Whose: the fastest lap there is of this car on this track, whoever drove it. It is on the card, in one file for all the tracks (below): read during the countdown, saved when nobody drives. */
#define G_AT 0x807B0000                      /* the second lap, above the files read ahead (S_END in scaffale.h), below src/sessanta.c's tables */
#define G_LOW 0x801C5300                     /* the first, between our programs (HIGH_END in tools/disco.py) and PRIM */
#define G_MAGIC 0x54534F47
#define G_MOST 7200                          /* steps, 30 a second: a lap over four minutes is not kept */
typedef struct { u32 magic; s32 of, key, n, time, best, base; u8 which, runs, whole, fresh;      /* of: track << 8 | real car; key: which lap is being written, -1 none; base: the step it began; fresh: the best is not packed yet */
    u16 name, day, split[4]; u8 automatic, idle, opened, row;                                    /* of the best; nobody is driving; the card was asked for this car's lap; its rows that are here */
    s32 file, part, want, saving, two; Packing pack; Bits bits; s32 tagged, tags[18];
    s32 second, raw, raw_part; u8 also, fails; u16 whose; Lap mine; Packing raw_pack; } Ghosts;                                   /* the file: 0 not looked for, 1 there, 2 none; whose part is in PART (track + 1); is being read (track); a packed lap in OUT waits for the card; two: the second card, 0 not looked for, 1 its file is there, 2 none.
     * second: a packed lap in OUT2 waits for the second card (its part + 1). also: the new lap is its driver's own best too, 2 = packed, OUT2 is not free yet. raw: the steps of a driver's own best that is no record, in the race's
     * working memory, 0 = none; mine: what goes with it. whose: the driver whose lap is looked at (SECOND) */
#define G ((Ghosts *)G_AT)
#define OUT ((Lap *)(G_AT + 0x100))
#define OUT_MOST 0x700
#define OUT2 ((Lap *)(G_AT + 0x800 + G_MOST * sizeof(Step)))      /* after the second lap */
#define LAPS(k) ((Step *)((k) ? G_AT + 0x800 : G_LOW))
_Static_assert(sizeof(Ghosts) <= 0x100 && G_LOW + G_MOST * sizeof(Step) <= PRIM_AT && G_AT + 0x800 + G_MOST * sizeof(Step) + OUT_MOST <= 0x807D4250, "BESTS in src/pagine.c");
#define STEPS_NOW ((&D_800DA3DC)[1])         /* the race's steps. Its clock is made of them, with a hundredth or two thrown in by chance (GAME/8006F758): never of use to say where a car was */
/* ---- the file: a head of 512 bytes as every file has, then a part a track: its mark, then the laps one after the other, one a car */
#define G_BLOCKS 7                           /* a ghost takes so many blocks of the card */
#define G_PART 0x1F80                        /* the longest part, and the room for one in memory */
static const u16 part_at[P_TRACKS + 1] = { 4, 39, 88, 128, 177, 221, 278, 334, 397, 448 };      /* a track's part of the file, in rows of 128 bytes: as long as its laps take */
/* The second card's file, 15 blocks: two parts a track, the cars of even number and the odd ones, one lap a car and driver. A part's number: 0-8 the first card's, then the second's */
static const u16 two_at[P_TRACKS + 1] = { 4, 80, 186, 272, 378, 474, 598, 720, 846, 958 };
#define PART_TWO(t, car) (P_TRACKS + 2 * (t) + ((car) & 1))
#define FOLK_PART PART_TWO(G->of >> 8, CAR_OF(G->of))
static s32 part_from(s32 p) { s32 t = p - P_TRACKS >> 1; return (p < P_TRACKS ? part_at[p] : two_at[t] + (p - P_TRACKS & 1 ? two_at[t + 1] - two_at[t] >> 1 : 0)) * 128; }
static s32 part_size(s32 p) { s32 t = p - P_TRACKS >> 1; return p < P_TRACKS ? (part_at[p + 1] - part_at[p]) * 128 : (two_at[t + 1] - two_at[t]) * 64; }
#define G_CARS 15                            /* there is room for the lap of every car there is today: who comes first leaves the others RESERVE each */
#define RESERVE(t) (part_size(t) / 18 & ~3)   /* a slow lap of that track, a knot every 40 steps */
typedef struct { u32 magic; u16 version, track; u8 laps[G_PART - 8]; } Part;
#define PART ((Part *)S_END)
#define PART_END ((u8 *)PART + part_size(PART->track))
#define WORK ((s32 *)(S_END + 0x2000))
#define PART_MAGIC 0x49524947
_Static_assert(sizeof(Part) == G_PART && P_TRACKS == 9 && 448 * 128 == G_BLOCKS * 0x2000 && 958 * 128 <= 15 * 0x2000 && S_END + 0x2000 + 12 * ((G_MOST - 1) / EVERY + 4) <= G_AT, "the work of a lap being packed");
static const u8 ghost_file[] = "BASLUS-01222-GHOSTS";      /* "-": the game does not take it for a driver (FRONTEND/80063120) */
extern s32 D_8004DA20[];                     /* the card's free blocks, when the menus last looked */
extern struct { u8 name[20]; s32 attr, size; u32 more[3]; } D_8005A3E4[15];      /* its files, then */
extern s32 D_800DA38C[2][9];                 /* the lap's clock at each checkpoint, 0 = the line */
extern u32 D_8004C664;                       /* the options: bit 30 = the ghost */
typedef struct { u8 p0[0x2A4]; s32 at[3]; u8 p1[0x31C - 0x2B0]; s32 axes[9]; u8 p2[0x6DC - 0x340]; u8 *body; u8 p6[0x6F0 - 0x6E0]; s32 *frame; u8 p5[0xA3A - 0x6F4]; s16 ground[4]; u8 p7[0xB1C - 0xA42]; u8 ghost, p3, still, p4; } GhostCar;
_Static_assert(__builtin_offsetof(GhostCar, still) == 0xB1E && __builtin_offsetof(GhostCar, body) == 0x6DC && __builtin_offsetof(GhostCar, ground) == 0xA3A, "GAME/800A2598, 8009E8E0, 800D5D90");
typedef struct Seen Seen;
void all_step(s32 i, s32 holder); s32 all_tick(s32 track, s32 car, const u8 *from, const u8 *end); Seen *all_who(s32 k, s32 *name);      /* src/tutti.c: the other drivers' laps with this car, and CLAUDIO's */
#define ALL (S->magic == S_MAGIC && S->ghosts >= 2)
void func_8007B190(u8 player); GhostCar *func_800A3060(s32 car); void func_8008DC68(GhostCar *); void func_800A2598(void);
u8 func_800212B0(void); u8 func_80021250(void); u8 func_8001CE08(void); u8 func_800CA030(s32); s32 func_800E8CB0(s32, s32); s32 func_800CA0E4(s32);
extern u32 D_8009EA10[];
void moto_drawn(s16 *cars, s16 n);        /* the body up on its springs, the wheels where they sit */
extern s16 D_800DE580[][4];                  /* how far each wheel has turned, 4096 = once */
#define TURNS 2173                           /* of that, for a metre on a wheel of 30 cm */

u8 *func_8002DE58(void *model, s32 piece); void func_8001BBDC(void *piece, s32 blend); void func_8002E03C(void *piece, s32 light);
#define GHOSTS (DRIVERS + 4)                 /* the job of card() */
#define SEEN_BY(piece) ((piece)[0xB5])       /* the views that draw it */
/* Our cars as ghosts. The game takes a ghost's piece 6 away (GAME/8009E8E0), the glass: on ours the cabin was gone with it. And it draws the
 * lamps, piece 14, as light added to what is behind, at twice their colour (GAME/8005E560): its own are black until they are lit, ours are pictures, and were white patches */
/* The Terios is dark: half see-through on the road it could hardly be seen ("they always have to be visible"). Its greys go up, all but the wheels', in the ghost's own colour tables only:
 * picture memory (640, 249), one row in two, as tools/auto.py lays the E3 file. Once, right after the race is loaded */
void func_80028754(s16 *rect, u16 *to); void func_800286F4(s16 *rect, u16 *from); void func_80028448(s32);
#define LIFT 17                              /* of 31 */
static void ghost_lift(void) {
    s16 r[4] = { 640, 249, 64, 1 };
    u16 c[64];
    s32 i, v;
    for (; r[1] < 255; r[1] += 2) {
        func_80028448(0); func_80028754(r, c); func_80028448(0);
        for (i = 0; i < 64; i++) if (c[i] & 0x7FFF) { v = (c[i] & 31) + LIFT; if (v > 31) v = 31; c[i] = (c[i] & 0x8000) | v * 0x421; }
        func_800286F4(r, c); func_80028448(0);
    }
}
static void ghost_whole(GhostCar *it) {
    u8 *glass = func_8002DE58(it->body, 6), *lamps = func_8002DE58(it->body, 14);
    if (rec_car(0) < CARS || !glass || SEEN_BY(glass)) return;
    SEEN_BY(glass) = SEEN_BY(it->body);
    if (lamps) { func_8001BBDC(lamps, 0); func_8002E03C(lamps, 0x60); }
    if (rec_car(0) == TERIOS) ghost_lift();
}

static s32 ghost_race(void) { return D_80050584.players == 1 && func_800212B0() && func_80021250() && !func_8001CDEC() && (u32)P_TRACK < P_TRACKS; }
#define HIS_OF 0x80                          /* in `of`: CLAUDIO's lap is looked at, so what is here is not the card's */
#define TWO_OF 0x40                          /* a driver's own best is, from the second card */
static s32 ghost_of(void) { s32 car = rec_car(0); return P_TRACK << 8 | P_CAR(car) | WAY | (HUNT->watch & CLAUDIOS ? HIS_OF : HUNT->watch & SECOND ? TWO_OF : 0); }
#define CAR_OF(of) ((of) & 0x3F)             /* with P_BACK: a lap backwards is another car's, for the cards and for whoever looks for it */
static s32 ghost_part(void) { s32 of = G->of; return of & TWO_OF ? PART_TWO(of >> 8, of) : of >> 8; }      /* where the lap to follow is */
static s32 car_on(GhostCar *it, s32 who, const Step *b) {      /* where the lap was at that step, its wheels turned by the way it made -> how long that was, 4096 a metre */
    s32 k, w, gone[3];
    for (k = 0; k < 3; k++) { gone[k] = (b->at[k] - it->at[k]) >> 4; it->at[k] = b->at[k]; }
    k = func_80016768(gone);
    if (k < 3 << 12) for (w = 0; w < 4; w++) D_800DE580[who][w] -= k * TURNS >> 12;
    giro_axes(b->turn, it->axes);
    return k;
}
static void car_down(GhostCar *it, s16 who) {
    s32 i;
    for (i = 0; i < 9; i++) it->frame[i % 3 * 3 + i / 3] = it->axes[i];      /* the frame, that the wheels hang from: the game's own routines take it from here */
    for (i = 0; i < 3; i++) it->frame[9 + i] = it->at[i];
    func_8008DC68(it);
    it->still = 0; moto_drawn(&who, 1); it->still = 1;
}
/* A record looked at: what the driving would have told the picture. The ground under the car (its shadow and its light: GAME/800BCF10), how fast its wheels turn, and from that the gear and the revs, by the
 * car's own ratios as its automatic gearbox chooses them (GAME/8009373C, 80084BC0): the lap on the card has the places, not the gears */
#define OF(car, at) ((s32 *)((u8 *)(car) + (at)))
s32 func_8009EC08(const s32 *at, s32 *normal, s16 *triangle, s16 *kind, s32 none); s32 func_80015140(s32, s32); void func_80082F7C(GhostCar *);
extern GhostCar *D_800DB1CC;                 /* whose driving is being worked out: set anew for each car */
static void car_tells(GhostCar *me, s32 k) {
    s32 i, most = *OF(me, 0x748), *ratio = OF(me, 0x770);
    s8 *gear = (s8 *)me + 0xABE;
    s16 kind;
    D_800DB1CC = me;
    func_80082F7C(me);                       /* its eight corners, from the frame */
    for (i = 0; i < 4; i++) {
        OF(me, 0x890)[i] = func_8009EC08(OF(me, 0x244 + 12 * i), OF(me, 0x448), &me->ground[i], &kind, me->at[1]);
        if (k < 3 << 12) OF(me, 0x814)[i] = k << 6;
    }
    *OF(me, 0xA1C) = 0x10000;                /* how close the camera follows: as on tarmac */
    k = *OF(me, 0x814);
    if (*gear < 1 || *gear > 6) *gear = 1;
    if (*gear < 6 && ratio[*gear + 1] > 0 && func_80015140(k, ratio[*gear]) > most - (most >> 5)) ++*gear;
    else if (*gear > 1 && func_80015140(k, ratio[*gear - 1]) < most - (most >> 2)) --*gear;
    k = func_80015140(k, ratio[*gear]);
    *OF(me, 0x758) = *OF(me, 0x760) = k < most ? k : most;
}
static u16 letters(const u8 *name) { return name ? letter(name[0]) | letter(name[1]) << 5 | letter(name[2]) << 10 : 0; }
/* ---- a driver's own best that is no record: the next lap is written over it at once, so its steps go into the race's working memory until nobody drives. No room there: it is not kept */
static void own_gone(s32 give) { if (G->raw && give) func_80027300((void *)G->raw); G->raw = 0; }
static void own_keep(s32 time, const u8 *name) {
    Ghosts *g = G;
    s32 i, car = CAR_OF(g->of);
    own_gone(1);
    if (!(g->raw = (s32)func_80026D20(g->n * sizeof(Step)))) return;
    func_80019B4C((void *)g->raw, LAPS(g->which), g->n * sizeof(Step));
    g->mine.steps = g->n; g->mine.time = time; g->mine.name = letters(name); g->mine.car = car; g->mine.automatic = func_8001EA9C(0); g->mine.laps = 0; g->mine.day = today(RECS->today) & 0x7FFF;
    for (i = 0; i < 4; i++) g->mine.split[i] = D_800DA38C[0][i + 1];
    g->raw_part = PART_TWO(g->of >> 8, car); g->raw_pack = (Packing){ 0, 0, EVERY };
}
static s32 out2_free(s32 part, const Lap *l) {      /* nothing waits in it, or a slower lap of the same driver with the same car */
    return !G->second || (PRIM->job != GHOSTS && G->second == part + 1 && OUT2->car == l->car && OUT2->name == l->name);
}
static s32 own_pack(s32 give) {              /* a piece of it, as ghost_pack() -> 1 = again, please */
    Ghosts *g = G;
    s32 r;
    if (!g->raw) return 0;
    if (g->two != 2) {
        if (!g->raw_pack.row && !g->raw_pack.round) { if (!out2_free(g->raw_part, &g->mine)) return 0; g->second = 0; }
        r = giro_pack(&g->raw_pack, (const Step *)g->raw, g->mine.steps, OUT2, OUT_MOST, WORK);
        if (!r) return 1;
        if (r < 0) {
            g->raw_pack = (Packing){ 0, 0, g->raw_pack.every + 4 };
            if (g->raw_pack.every <= WIDEST) return 1;
        } else {
            g->mine.size = OUT2->size; g->mine.every = OUT2->every;
            func_80019B4C(OUT2, &g->mine, sizeof(Lap)); OUT2->sum = giro_sum(OUT2);
            g->second = g->raw_part + 1;
        }
    }
    own_gone(give);
    return 0;
}
static void own_finish(s32 give) {           /* the race's working memory is about to go: at once, the screen is black */
    if (G->magic != G_MAGIC || !G->raw) return;
    if (!G->fresh) while (own_pack(give)) ;      /* a record being packed is using WORK */
    own_gone(give);
}
void ghost_step(void) {                      /* once a step of the race, after everybody has moved; on our own stack (ghost_gate) */
    Ghosts *g = G;
    GhostCar *me, *it;
    s32 key, i, angle[3];
    s16 mine = func_800A31F4() - 1;
    Step *b;
    if (g->magic != G_MAGIC || !ghost_race() || !func_8001CE08()) return;
    me = func_800A3060(0); it = func_800A3060(mine);
    if (it == me || !it->ghost) return;
    key = func_800CA078(0);
    if (key < 0 && !HUNT->on) key = 0;       /* a race that starts from standing: its first lap is from the go */
    if ((D_800DA328[0][0] != DRIVING && !(CUP && D_800DA328[0][0] == DRIVING + 1)) || g->of != ghost_of() || HUNT->watch) key = -1;      /* the tournament's last lap ends the race: it is kept too */
    if (key > g->key && g->key >= 0 && g->whole && g->n) {       /* a lap is done, and all of it was written */
        s32 time = func_800E8CB0(0, func_800CA0E4(0));
        const u8 *name = func_8001E2B4(0);
        s32 own = time > 0 && time < NO_TIME && name && !GUEST(name) && g->two != 2, was = own ? prim_personal(name, P_TRACK, CAR_OF(g->of)) : 0;
        own = own && (!was || time <= was);      /* lap() may have written it already */
        if (time > 0 && time < NO_TIME && (!g->best || time < g->time)) {
            if (own) own_gone(1);
            g->raw_pack = (Packing){ 0, 0, EVERY }; g->also = own;      /* the two share WORK */
            g->time = time; g->best = g->n; g->which ^= 1;
            for (i = 0; i < 4; i++) g->split[i] = D_800DA38C[0][i + 1];
            g->name = letters(name);
            g->day = today(RECS->today) & 0x7FFF; g->automatic = func_8001EA9C(0);
            g->pack = (Packing){ 0, 0, EVERY }; g->fresh = g->opened = 1;
        } else if (own) own_keep(time, name);
    }
    if (key != g->key) { g->key = key; g->base = STEPS_NOW; g->n = 0; g->whole = 1; }
    i = STEPS_NOW - g->base;
    if (key >= 0 && i >= g->n) {
        if (i > g->n || i >= G_MOST) g->whole = 0;
        else {
            b = &LAPS(g->which)[g->n];
            giro_angles(me->axes, angle);
            for (i = 0; i < 3; i++) { b->at[i] = me->at[i]; b->turn[i] = g->n ? giro_turn(angle[i], b[-1].turn[i]) : angle[i]; }
            i = g->n++;
        }
    }
    ghost_whole(it);
    for (i = 0; i < 4; i++) it->ground[i] = me->ground[i];      /* the light on it comes from the ground under its wheels (GAME/800D5D90), which only the physics looks for: it kept the shade of the start for ever */
    i = STEPS_NOW - g->base;
    if (ALL) all_step(key >= 0 ? i : -1, g->best ? g->name : -1);
    it->still = 1;
    g->runs = key >= 0 && g->best;
    if (g->runs) car_on(it, mine, &LAPS(g->which ^ 1)[i < g->best ? i : g->best - 1]);
    else { it->at[0] = me->at[0]; it->at[1] = me->at[1] - (1000 << 16); it->at[2] = me->at[2]; }      /* nobody to follow: under the ground */
    car_down(it, mine);
    if (!HUNT->watch || !g->best || D_800DA328[0][0] > DRIVING) return;
    if (D_800DA328[0][0] != DRIVING) g->n = 0; else if (++g->n >= g->best) g->n = 0;      /* a record looked at: his own car on the lap, from the go; at the end again */
    me->still = 1;
    i = car_on(me, 0, &LAPS(g->which ^ 1)[g->n]);
    car_down(me, 0);
    car_tells(me, i);
    func_8007B190(0);                        /* the camera: the game does not move it for a car whose driving is taken away (GAME/8006AFA0) */
}
#define G_STR_(x) #x
#define G_STR(x) G_STR_(x)
__asm__(".text\n.set push\n.set noreorder\n.set noat\n.globl ghost_gate\nghost_gate:\n lui $8, (" G_STR(PRIM_STACK) ") >> 16\n ori $8, $8, (" G_STR(PRIM_STACK) ") & 0xFFFF\n sw $29, -8($8)\n sw $31, -4($8)\n"
        " jal ghost_step\n addiu $29, $8, -24\n lw $31, 20($29)\n lw $29, 16($29)\n j func_800A2598\n nop\n.set pop");
void ghost_gate(void);
/* The splits. The game compares with the track's record, whoever drove it and with any car: always the Panda. Ours: at the checkpoints the lap the ghost drives, at the line this car's record.
 * No lap, no numbers: the ones of a record from before are not known. In the place of 80023078 and 8002347C where GAME/800B412C takes them, on the game's own stack */
s32 func_80023078(void); s32 func_8002347C(s32 at);
extern s32 D_800D71D8; extern u8 D_800E11FC;       /* a time that means "nothing to beat"; 0 = they are to be taken again */
static s32 split_ours(void) { return G->magic == G_MAGIC && D_80050584.players == 1 && func_800212B0() && G->of >> 8 == P_TRACK; }
s32 split_best(void) {
    s32 record = PRIM->shown[0][1].time;
    if (!split_ours()) return WAY ? D_800D71D8 : func_80023078();
    return !G->best ? D_800D71D8 : record && record < G->time ? record : G->time;
}
s32 split_at(s32 at) {
    if (!split_ours()) return WAY ? 0 : func_8002347C(at);
    return !at || !G->best ? 0 : at < 5 && G->split[at - 1] ? G->split[at - 1] : G->time;
}
/* The name of who drove it, small, over its roof: from TAG_NEAR to TAG_FAR metres from the camera, never over his own car. Between the camera and his car too: the roof is above the screen then, and the name stays at its edge (/apps, 30/12: 3 pictures of 16 had none).
 * With the race's box (src/riquadro.c), on the game's own stack. Where the ghost and the camera are is what the last picture was drawn with: between two steps too (src/sessanta.c) */
struct Seen { u8 p0[0x78]; s32 turned[9], at[3]; };     /* a node of the scene, as in src/sessanta.c: where it is in the world */
extern Seen *D_800DAD94[];                   /* a view's camera */
extern s32 D_80056EA8[], D_80049D50;         /* the world as the camera sees it; the lens */
void func_80015288(s32 *to, const s32 *v, const s32 *turned);
extern Col D_800D7214;
#define TAG_NEAR 1
#define TAG_FAR 45
#define TAG_TOP 12
static __attribute__((noinline)) s32 tag_over(s32 a, s32 b) { return a / b; }
#define TAGS (G->tags)
#define tagged (G->tagged)                   /* where the names of this picture are: one never goes over another, the first ones have it (they all stand together at the line) */
static void tag(const Seen *n, u32 name) {
    Seen *eye = D_800DAD94[0];
    const u8 *text;
    Name *who;
    u8 key[4], cut[8];
    s32 v[3], i, x, y;
    for (i = 0; i < 3; i++) {
        s32 c = name >> 5 * i & 31;
        key[i] = c < 26 ? 'a' + c : c == 26 ? ' ' : c == 27 ? '.' : 0;
        v[i] = n->at[i] - eye->at[i];
        if (v[i] > TAG_FAR << 16 || v[i] < -(TAG_FAR << 16)) return;
    }
    key[3] = 0;
    v[1] += 0x1C000;                         /* 1.75 m over its middle */
    func_80015288(v, v, D_80056EA8);
    for (i = 0; i < 3; i++) v[i] >>= 8;
    if (v[2] < TAG_NEAR << 8 || v[2] > TAG_FAR << 8) return;
    x = (D_80049A00->w >> 1) + tag_over(v[0] * D_80049D50, v[2]);
    y = (D_80049A00->h >> 1) - tag_over(v[1] * (D_80049D50 * 5 >> 3), v[2]) - 9;
    if (y < TAG_TOP) y = TAG_TOP;
    if (x < 20 || x > D_80049A00->w - 20 || y > D_80049A00->h - 60) return;
    for (i = 0; i < tagged; i++) if (x - TAGS[2 * i] < 44 && TAGS[2 * i] - x < 44 && y - TAGS[2 * i + 1] < 9 && TAGS[2 * i + 1] - y < 9) return;
    TAGS[2 * tagged] = x; TAGS[2 * tagged++ + 1] = y;
    who = name_find(key);
    text = name == 0x7FFF ? (const u8 *)"Claudio" : who ? who->name : key;
    for (i = 0; i < (name == 0x7FFF ? 7 : 5) && text[i] && text[i] != ' '; i++) cut[i] = text[i];
    cut[i] = 0;
    func_80019DF0(0, cut, x, y, &D_800D7214, 0x22);
}
extern s8 D_800E14AC[];                      /* ticks left of the message after a lap */
static void ghost_tag(void) {
    Ghosts *g = G;
    GhostCar *it;
    Seen *n;
    s32 i, name;
    tagged = 0;
    if (D_800E14AC[0] > 0) return;           /* «fastest time» is on the screen, just where the ghost's name is as a lap begins */
    if (g->magic != G_MAGIC || !ghost_race() || !D_800DAD94[0] || func_80066734()) return;
    it = func_800A3060(HUNT->watch ? 0 : func_800A31F4() - 1);      /* a record looked at: over the car on the lap */
    n = *(Seen **)((u8 *)it + 0x6D8);
    if ((HUNT->watch ? g->best : g->runs && it->ghost) && n) tag(n, g->name);
    if (ALL) for (i = 0; i < 8; i++) if ((n = all_who(i, &name))) tag(n, name);
}
void race_box(s32 p, Rect *at) { riquadro(p, at); ghost_tag(); }
static void ghost_hooks(void) {              /* the race's program is new: its last call of a step, and the game's own start of the ghost, which does nothing any more */
    u32 *p;
    if (D_8009EA10[0] == 0x03E00008) return;
    for (p = (u32 *)0x8006AFA0; p < (u32 *)0x8006BB44; p++) if (*p == CALL(func_800A2598)) *p = CALL(ghost_gate);
    for (p = (u32 *)0x800B412C; p < (u32 *)0x800B4600; p++) if (*p == CALL(func_80023078)) *p = CALL(split_best); else if (*p == CALL(func_8002347C)) *p = CALL(split_at); else if (*p == CALL(func_8006F8C4)) *p = CALL(line_clock);
    for (p = (u32 *)0x80067358; p < (u32 *)0x80067700; p++) if (*p == CALL(func_800B4824)) *p = CALL(race_says);
    for (p = (u32 *)0x8006C990; p < (u32 *)0x8006CB64; p++) if (*p == CALL(func_80099F80)) *p = CALL(once_more);
    p = (u32 *)func_8006F90C; p[0] = CALL(line_finish) - 0x04000000; p[1] = 0;      /* j, not jal */
    D_8009EA10[0] = 0x03E00008; D_8009EA10[1] = 0;
    code_new();
}

/* ---- the laps on the card ---- */
static Lap *next_lap(Lap *l) { return (Lap *)((u8 *)l + l->size); }
static s32 lap_whole(const Lap *l) { return (u8 *)(l + 1) <= PART_END && l->size >= sizeof(Lap) && !(l->size & 3) && (u8 *)l + l->size <= PART_END && l->sum == giro_sum(l); }
static void wipe(void *from) { func_80019B00(from, 0, PART_END - (u8 *)from); }
static void part_read(s32 track) {           /* as the card gave it: what is not whole is not there */
    Part *p = PART;
    Lap *l = (Lap *)p->laps;
    if (p->magic != PART_MAGIC || p->version != 1 || p->track != track) { p->magic = PART_MAGIC; p->version = 1; p->track = track; }      /* track: the part's number */
    else while (lap_whole(l)) l = next_lap(l);
    wipe(l);
    G->part = track + 1;
}
static Lap *part_find(s32 car, s32 name, s32 *others, s32 *room) {      /* this car's lap (name -1: whoever drove it); how many other cars there are, and the bytes they leave */
    Lap *l, *is = 0;
    *others = 0; *room = PART_END - PART->laps;
    for (l = (Lap *)PART->laps; lap_whole(l); l = next_lap(l)) if (l->car == car && (name < 0 || l->name == name)) is = l; else { ++*others; *room -= l->size; }
    return is;
}
static void part_close(u32 *to, const u32 *from) {      /* what is from `from` on comes down to `to` */
    while ((u8 *)from < PART_END) *to++ = *from++;
    wipe(to);
}
static s32 part_thin(void) {                 /* the second card is short of room: the longest lap that can lose half its knots -> 0 = none can */
    Lap *l, *is = 0;
    u32 *from;
    for (l = (Lap *)PART->laps; lap_whole(l); l = next_lap(l)) if (2 * l->every <= WIDEST && (!is || l->size > is->size)) is = l;
    if (!is) return 0;
    from = (u32 *)next_lap(is);
    if (!giro_thin(is, WORK)) return 0;
    part_close((u32 *)next_lap(is), from);
    return 1;
}
static s32 part_put(Lap *new, s32 name) {    /* 1 = to be written; 0 = the card has a faster one, or no room. name -1: the first card, one lap a car; there a lap comes packed to measure */
    s32 others, room, i;
    Lap *was, *l;
    while (was = part_find(new->car, name, &others, &room), new->size > room || (was && was->time <= new->time))
        if ((was && was->time <= new->time) || name < 0 || (!part_thin() && !giro_thin(new, WORK))) return 0;
    if (was) part_close((u32 *)was, (u32 *)next_lap(was));
    for (l = (Lap *)PART->laps; lap_whole(l); l = next_lap(l)) ;
    for (i = 0; i < new->size / 4; i++) ((u32 *)l)[i] = ((const u32 *)new)[i];
    return 1;
}
static s32 ghost_waits(void) { return G->fresh && G->saving && G->saving != G->of + 1 && G->file == 1; }
static void ghost_pack(void) {               /* a piece of the new lap: one row moved once nearer to the steps, some 40 pictures in all */
    Ghosts *g = G;
    s32 r, others, room, most = OUT_MOST;
    if (PRIM->job == GHOSTS) return;
    if (ghost_waits()) return;               /* the one before is still to be written */
    if (g->file == 1) {
        if (g->part != (g->of >> 8) + 1) return;      /* how much room there is: ghost_wants() */
        part_find(CAR_OF(g->of), -1, &others, &room);
        s32 least = RESERVE(g->of >> 8);
        r = others < G_CARS ? room - least * (G_CARS - 1 - others) : room;
        if (r < least) r = room < least ? room : least;
        if (r < most) most = r;
    }
    if (!g->pack.row && !g->pack.round) g->saving = 0;
    r = giro_pack(&g->pack, LAPS(g->which ^ 1), g->best, OUT, most, WORK);
    if (!r) return;
    if (r < 0) { g->pack = (Packing){ 0, 0, g->pack.every + 4 }; if (g->pack.every > WIDEST) g->fresh = 0; return; }
    OUT->time = g->time; OUT->name = g->name; OUT->car = g->of; OUT->automatic = g->automatic; OUT->laps = 0; OUT->day = g->day;
    for (r = 0; r < 4; r++) OUT->split[r] = g->split[r];
    OUT->sum = giro_sum(OUT);
    g->fresh = 0; g->saving = g->of + 1;
    if (g->also) g->also = 2;
}
static void ghost_also(void) {               /* the record is its driver's own best too: for the second card */
    s32 part = PART_TWO(G->of >> 8, OUT->car);
    if (G->two != 2) { if (!out2_free(part, OUT)) return; func_80019B4C(OUT2, OUT, OUT->size); G->second = part + 1; }
    G->also = 0;
}
static void ghost_open(const Lap *l) {       /* a lap, a row a picture, where the ghost follows it: this car's on the card, or CLAUDIO's */
    Ghosts *g = G;
    s32 room;
    if (g->best || !l || !l->steps || l->steps > G_MOST || l->every < EVERY) { g->opened = 1; return; }
    if (!g->row) g->bits = giro_begin(l);
    if (!giro_open(l, g->row, &g->bits, WORK, LAPS(g->which ^ 1))) { g->opened = 1; return; }
    if (++g->row < ROWS) return;
    g->time = l->time; g->best = l->steps; g->name = l->name; g->automatic = l->automatic; g->day = l->day;
    for (room = 0; room < 4; room++) g->split[room] = l->split[room];
    g->opened = 1; D_800E11FC = 0;
}
static const Lap *his_lap(void) {            /* CLAUDIO's with this car on this track, in the file of src/tutti.c: its head says how many and where */
    const u32 *head = (const u32 *)S->all;
    const Lap *l = (const Lap *)(S->all + head[4]);
    s32 i;
    for (i = head[3]; i > 0; i--, l = (const Lap *)((const u8 *)l + l->size)) if (l->laps == G->of >> 8 && l->car == CAR_OF(G->of)) return l;
    return 0;
}
static void ghost_tick(s32 race) {           /* once a picture */
    Ghosts *g = G;
    s32 i;
    if (g->magic != G_MAGIC) { func_80019B00(g, 0, sizeof(Ghosts)); g->magic = G_MAGIC; g->of = g->key = -1; }
    if (!race) {
        D_8004C664 |= 1 << 30;               /* always there */
        if (!g->file) for (i = 0; i < 15; i++) if (alike((const char *)D_8005A3E4[i].name, (const char *)ghost_file)) g->file = 1;
    }
    g->idle = !race || D_800DA328[0][0] != DRIVING || func_80066734();
    if (!g->idle) return;
    if (g->two == 2) g->second = 0;
    if (g->fresh) { ghost_pack(); return; }
    if (g->also == 2) ghost_also();
    if (own_pack(1)) return;
    if (!race || !ghost_race()) return;
    if (D_800DA328[0][0] <= 5 && g->of != ghost_of()) { g->of = ghost_of(); g->best = g->time = g->n = g->opened = g->row = 0; g->key = -1; }
    if (g->of & HIS_OF) {                    /* his: from the disc's file, never from the card */
        if (S->magic != S_MAGIC || S->ghosts != 2) return;
        if (!g->opened) ghost_open(his_lap());
        if (g->opened) ghosts_gone(0);
        return;
    }
    if (!g->opened && g->part == ghost_part() + 1) { s32 others, room; ghost_open(part_find(CAR_OF(g->of), g->of & TWO_OF ? g->whose : -1, &others, &room)); return; }
    if (S->magic != S_MAGIC || S->ghosts != 2) return;      /* the others: when his is here, or there is no file to wait for */
    if (D_800DA328[0][0] != 5) ghosts_gone(0);
    else if (g->opened || g->file != 1) {      /* the record comes first; then CLAUDIO's is made while the second card is read */
        s32 here = g->two == 1 && g->part == FOLK_PART + 1;
        if (all_tick(g->of >> 8, CAR_OF(g->of), here ? PART->laps : 0, PART_END) && (here || g->two != 1)) ghosts_gone(0);
    }
}
static s32 ghost_wants(s32 race) {           /* the part that has to be read, -1 = none */
    Ghosts *g = G;
    s32 p = HUNT->peek - 1;
    if (!race && p >= 0 && (p < P_TRACKS ? g->file : g->two) == 1 && !g->fresh && !g->saving && !(g->second && g->two == 1)) return g->part == p + 1 ? -1 : p;
    if (race && !g->fresh && g->two == 1 && (g->opened || g->file != 1) && D_800DA328[0][0] == 5 && !HUNT->watch && S->magic == S_MAGIC && S->ghosts && S->ghosts < 3 && ghost_race() && g->of >= 0)
        return g->part == FOLK_PART + 1 ? -1 : FOLK_PART;      /* the other drivers' laps with this car */
    p = g->fresh ? g->of >> 8 : ghost_part();
    if ((p < P_TRACKS ? g->file : g->two) != 1 || !g->idle || (!g->fresh && (!race || g->opened || g->of < 0 || g->of & HIS_OF || !ghost_race()))) return -1;
    return g->part == p + 1 ? -1 : p;
}
static s32 kept(s32 part, s32 car, s32 name) {
    Ghosts *g = G;
    s32 others, room;
    Lap *l;
    HUNT->peek = part + 1;
    if (g->magic != G_MAGIC || (part < P_TRACKS ? g->file : g->two) != 1) return 0;
    if (g->part != part + 1) return -1;
    l = part_find(car, name, &others, &room);
    return l ? l->time : 0;
}
s32 ghost_kept(s32 track, s32 car) { return kept(track, car, -1); }
s32 ghost_his(s32 track, s32 car, const u8 *key) { return kept(PART_TWO(track, car), car, letters(key)); }
void ghost_pick(const u8 *key) { G->whose = letters(key); }
s32 ghost_picked(const u8 *key) { return G->whose == letters(key); }
enum { G_READ = 20, G_SAVE, G_PUT, G_MAKE, G_MAKE2, G_TWO, G_TAKE2, G_TWO2 };
#define TWO 0x10                             /* the library's number of the second card (SLUS/8003EC68) */
static void two_lost(void) {                 /* taken away, or changed: looked for again in the menus, a few times */
    G->two = ++G->fails > 3 ? 2 : 0; G->part = 0;
    D_8005A8C0 = 0;                          /* card() would take the first card for the new one */
    PRIM->pause = 120;
}
static s32 ghost_begin(s32 step, s32 part) {      /* -> the card is at work */
    s32 r = part < P_TRACKS ? roomy(ghost_file, 0) : func_80042830(TWO, ghost_file, 1);
    if (r && part >= P_TRACKS) { two_lost(); return 0; }
    if (r) { if (r == 5) G->file = 2; PRIM->pause = 300; return 0; }
    PRIM->job = GHOSTS; PRIM->step = step;
    G->part = G->row = 0;
    G->want = part;
    func_800429FC(PART, part_from(part), part_size(part));
    return 1;
}
static void ghost_make(s32 card, s32 blocks) {               /* once for ever, with the menus still: the console stops while it writes the card's list */
    static const u8 title[] = "CMR2 Ghosts";
    u8 *to = D_8005A3A4;
    s32 i, r = func_80043254(card, ghost_file, blocks), *is = card ? &G->two : &G->file;
    *is = r == 6 ? 1 : 2;
    if (r || func_80042830(card, ghost_file, 1)) return;
    D_8005A644[0] = 'S'; D_8005A644[1] = 'C'; D_8005A644[2] = 0x11; D_8005A644[3] = blocks;
    for (i = 0; title[i]; i++) { u32 c = func_8003EB58(title[i]); if (c) { *to++ = c >> 8; *to++ = c; } }
    *to = 0;
    func_80043520(D_8005A644 + 4, D_8005A3A4, 0x40);
    PRIM->job = GHOSTS; PRIM->step = card ? G_MAKE2 : G_MAKE;
    func_80042C64(D_8005A644, 0, 0x200);
}
static s32 ghost_to_make(void) { return G->magic == G_MAGIC && !G->file && D_8004DA20[0] >= G_BLOCKS; }
/* The second card: every driver's best lap with every car on every track, in one file that takes all of it. Looked for once, with the menus still, because
 * the library waits for a card that is not there; without it, or with no room on it, everything is as with one. It has no list in memory: the file is opened to know */
#define TWO_BLOCKS 15
s32 func_8004219C(s32 card); void func_80042520(s32 card);      /* is there one; take it: it is new */
static void two_find(void) { G->two = 2; PRIM->job = GHOSTS; PRIM->step = G_TWO; func_8004219C(TWO); }      /* in the background: a new card takes a second to answer */
static void two_said(s32 r) {
    s32 step = PRIM->step;
    if (r == 3 && step == G_TWO) { PRIM->step = G_TAKE2; func_80042520(TWO); return; }      /* new: taken, and asked again, because the taking says «new» once more (as SLUS/8003EC68 does) */
    if (step == G_TAKE2 && r != 4) { PRIM->step = G_TWO2; func_8004219C(TWO); return; }
    PRIM->job = 0;
    if (r) return;                           /* none, or never formatted: his to do, never ours */
    if (!(r = func_80042830(TWO, ghost_file, 1))) { func_800429B8(); G->two = 1; }
    else if (r == 5) ghost_make(TWO, TWO_BLOCKS);
}
static void ghost_card(s32 bad) {            /* the card has done what was asked */
    Ghosts *g = G;
    s32 step = PRIM->step;
    s32 two = g->want >= P_TRACKS;
    if (step == G_SAVE && !bad) {
        part_read(g->want);
        if (!two && g->two == 1 && !g->second && !g->raw) {      /* the record that is beaten here was somebody's best: to the second card, if it is not there yet */
            s32 others, room;
            Lap *was = part_find(OUT->car, -1, &others, &room);
            if (was && was->name != OUT->name && was->time > OUT->time && was->size <= OUT_MOST) { func_80019B4C(OUT2, was, was->size); g->second = PART_TWO(g->want, was->car) + 1; }
        }
        if (two ? part_put(OUT2, OUT2->name) : part_put(OUT, -1)) {
            PRIM->step = G_PUT;
            func_80042C64(PART, part_from(g->want), part_size(g->want));
            return;
        }
        if (two) g->second = 0; else g->saving = 0;
    }
    func_800429B8();
    PRIM->job = 0;
    if (step < G_MAKE && two && bad) { two_lost(); return; }
    if (step == G_MAKE2) { g->two = bad ? 2 : 1; return; }
    if (step == G_MAKE) { g->file = bad ? 2 : 1; PRIM->pause = 60; HUNT->moved = 1; return; }
    if (bad) { g->part = 0; PRIM->pause = 120; return; }
    if (step == G_READ) part_read(g->want);
    if (step == G_PUT) { if (two) g->second = 0, g->fails = 0; else g->saving = 0; }
}
