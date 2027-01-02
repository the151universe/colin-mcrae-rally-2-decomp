/* primati.h — the best lap, the laps and the time of every driver with every car on every track. Two copies of a Block
 * lie in the part of each driver's own file that the game never uses; the older one is written, so one good copy is always there. */
#pragma once
#include "drivers.h"
#include "skins.h"
#define P_MAGIC 0x4D495250                   /* "PRIM" */
#define P_VERSION 1
#define P_TRACKS 9                           /* group x 3 + race: the eight of the arcade, and the ninth */
#define P_CARS 20                            /* real cars, never paints: 16 today (the Ancillotti the 16th) */
/* Backwards. A car's number with P_BACK is that car backwards, for everybody who takes a real car: prim_car, prim_personal,
 * the laps on the cards. A driver's best times that way lie in the last three of the five places kept for new cars, on every track: a time a car, bit 15 = automatic gearbox, 0 = none. So the card keeps its shape, and what is
 * there stays as it is; two places for new cars are left, as many as the ninth track has (P_NINTH) */
#define P_REAL 17
#define P_BACK 0x20
#define BACKS(b, t) ((u16 *)&(b)->p[t][P_REAL])
#define P_CARD 0x880                         /* in the file: the first copy; the second right after it. The game writes +0x200 to +0x880 */
#define P_TRACK (D_80050584.group * 3 + D_80050584.race)
typedef struct {
    u16 time;                                /* best lap in hundredths, 0 = none */
    u16 day;                                 /* of that lap: bits 0-14 as in records.h, 0 = not known; bit 15 = automatic gearbox */
    u16 laps, last;                          /* laps driven; the day of the last one, 0 = not known */
    u32 driven;                              /* time driven, hundredths */
} Pair;
typedef struct {
    u32 magic;
    u16 version; u8 tracks, cars;
    u32 sum;                                 /* of every other word of the block */
    u32 seq;                                 /* one more at every writing: of two good copies the higher is the newer */
    u8 file[8];                              /* the eight letters that end the file's name: a new file may hold the leftovers of a deleted driver */
    u8 key[4];
    u32 played;                              /* time driven in all races, rallies too, hundredths */
    u8 rest[112];                            /* zero */
    Pair p[P_TRACKS][P_CARS];
} Block;
_Static_assert(sizeof(Pair) == 12 && sizeof(Block) == 0x900 && !(sizeof(Block) & 0x7F), "the card is written 128 bytes at a time");
_Static_assert(P_REAL == 17 && (P_CARS - P_REAL) * sizeof(Pair) >= P_REAL * 2, "a time a car");
_Static_assert(P_CARD + 2 * sizeof(Block) <= 0x2000, "two copies in one block of the card");
/* a car's place: the game's 21 by base model (0-12: all the paints of a car have the same), ours after them */
#define P_CAR(car) ((car) < CARS ? func_8001C074(car) : 13 + (car) - CARS)
/* the best of each car on the ninth track, whoever drove it: in the 70 free bytes of our table in the settings file (CarRecs.pad), at an even place */
typedef struct { u16 time, name; } Ninth;    /* time: bits 0-14, bit 15 automatic, 0 = none; name: three letters of 5 bits, a-z = 0-25, space 26, full stop 27, nothing 28, another 29 */
#define P_NINTH 17
_Static_assert(P_NINTH * sizeof(Ninth) <= sizeof(((CarRecs *)0)->pad), "17 cars");

/* In memory (src/primati.c, only with 8 MB): every driver met since the game was switched on, over all that the game, src/sessanta.c's tables (up to 801DFC60) and the menus use, below CARD */
typedef struct { _Alignas(4) u16 time; u16 day; u8 name[4]; } Best;      /* 0 = none; day as in Pair */
/* a row of the race's box (src/riquadro.c): time 0 = none; fresh: the last lap has beaten it */
typedef struct { u16 time; u8 fresh, none; u8 name[4]; } Shown;
#define MET 16                               /* drivers in memory: a card with the laps on it holds eight. It was 18 until 31/12: 9 KB for the code of the tracks backwards */
typedef struct {
    u32 magic;
    s32 clock;                               /* the race's, at the last picture */
    u32 total;                               /* D_8004D9E8 when it was last looked at */
    u32 ninth_seen;                          /* the sum of the last settings of the card whose ninth track was taken */
    s32 job, step, pause;                    /* the card: whose file (place in d + 1), 0 = nothing going on */
    u32 slot, to;                            /* which of the game's four drivers; which copy is written */
    u32 raced;                               /* a race since the menus were last here */
    u8 state[DRIVERS], more[DRIVERS];        /* his file: 0 not read yet, 1 read, 2 of a newer disc, never touched; a lap to save */
    u32 shown_of;                            /* what `shown` was made for; or: */
    Shown shown[2][3];                       /* each player on the screen: any car, this car, his own with this car */
    Block d[MET];                            /* magic and key are there from the driver's first moment; the rest of the head since his file was read */
    Block was[MET];                          /* as the card had him the last time the two were one: d - was = what is not on the card yet */
    Block in[2], out;
    u32 stack[0x200];
} Prim;
enum { NOT_RACING, A_LAP, OTHERS };           /* shown_of: to be made again, and why */
#ifndef PRIM_AT
#define PRIM_AT 0x801E8580
#endif
#define PRIM ((Prim *)PRIM_AT)
#define PRIM_STACK 0x801FC900                /* its end: right after stack[] */
_Static_assert(PRIM_AT + sizeof(Prim) == PRIM_STACK && __builtin_offsetof(Prim, d) == 0x80, "src/primati.c prim_saver");
#ifdef CARD
_Static_assert(PRIM_AT + sizeof(Prim) <= CARD, "it would run into what is read from the card");
#endif
/* A page of the menus wants the numbers of a driver who is not in memory (src/pagine.c): it fills the rest, then writes ASKED. card() reads his file when it has
 * nothing to save; the good copy goes into `to` (its magic 0: there is none, or it is a newer disc's), or NOT_GIVEN: the file cannot be read. */
typedef struct { volatile u32 state; Block *to; u8 file[24], key[4]; } Ask;
enum { NOTHING, ASKED, GIVEN, NOT_GIVEN };
#define ASK ((Ask *)PRIM_STACK)
#define SECOND 8                             /* another: it is a driver's own best, from the second card; */
#define FOLK 16                              /* and: it was chosen on the page of the drivers (src/pagine.c) */
#define CLAUDIOS 4                           /* a bit of HUNT->watch: the lap looked at is CLAUDIO's, from the disc, and not the card's */
#ifdef CARD
_Static_assert(PRIM_STACK + sizeof(Ask) <= CARD, "it would run into what is read from the card");
#endif
/* Record Hunting (src/caccia.c): here, because it outlives the menus. dice goes on at every picture; on = a race of it was begun, the menus have not come back yet;
 * any = a pair was chosen, the last is this: track, real car, the paint; why: 0 = still looking, 1 no record, 2 few laps, 3 slower than usual; laps = everybody's; moved: a saved moment woke up, the card may be another one (src/pilots.c list_again).
 * The rest is for going from one race to the next without the menus (src/ancora.c). open: the tracks that can be raced, a bit each; paint: the car as this driver has it, -1 = locked; driven: everybody's laps; times: each car's
 * record; beaten: pictures since a lap beat it, 0 = none; asking: pictures our page has been open; next: the next race is wanted, 2 = the one chosen ahead; flying: the line was crossed; why_open: our page is there for a record; known: driven is everybody's; ahead: the race after this one is chosen already, then */
typedef struct { u8 track, real; s16 car; u8 why; s32 laps; } Pick;
typedef struct { u32 dice; u8 on, any, track, real; s16 car; u8 why, moved; s32 laps;
    u8 beaten, asking, next, flying, why_open, known; s16 paint[P_CARS]; u16 open, driven[P_TRACKS][P_CARS], times[P_TRACKS][P_CARS]; u32 time; Pick then; u8 ahead;
    u8 held, quiet, dark, watch, peek, cup; u16 laps3[2][P_TRACKS]; u8 back, many, turns[P_TRACKS], rides[2][P_TRACKS], endless; u16 gone[2]; s32 began; } Hunt;              /* not of the hunt, only here there is room (src/primati.c make()): the new driver whose file is still to be made, his place among the game's four + 1; pictures without a button; pictures of the menus still to come out of the black, back from a race (src/scaffale.h, src/cars.c); a record is being looked at (src/fantasma.h): its car drives itself and nothing is written; the part of the two cards + 1 whose laps the pages of the records want (src/fantasma.h); cup: the tournament is being raced (src/ancora.c), and each driver's best lap on each track of it, hundredths, 0 = not raced yet; + 2: another car at every track; many, turns, rides: how many tracks, which, one after the other, and each driver's car there; back: the tracks are driven from the finish to the start (BACK); endless: two race without a last lap, gone: laps each one's tables no longer have, began: when the first one passed the line, 0 = the tables know (endless_laps() in src/ancora.c) */
#define WAY (HUNT->back && (HUNT->on || HUNT->watch) ? P_BACK : 0)      /* in a race */
#define DARK 12
#define HUNT ((Hunt *)(PRIM_STACK + 0x28))
_Static_assert(sizeof(Ask) <= 0x28 && __builtin_offsetof(Hunt, beaten) == 16, "the shape of Ask and Hunt");
#ifdef CARD
_Static_assert(PRIM_STACK + 0x28 + sizeof(Hunt) <= CARD, "it would run into what is read from the card");
#endif
s32 hunt_pick(s32 only_new);                              /* src/ancora.c: from open, paint and driven -> 0 = nothing to pick */
s32 ghost_kept(s32 track, s32 car);                         /* src/fantasma.h, for the menus: the time of the lap the card has, 0 = none, -1 = still being read */
s32 ghost_his(s32 track, s32 car, const u8 *key);           /* the same of a driver's own best, on the second card */
void ghost_pick(const u8 *key); s32 ghost_picked(const u8 *key);      /* whose lap is to be looked at; is it his */
void prim_lend(const Block *b);                           /* the file of a driver was read: his times backwards are kept, for prim_car() */
void prim_ask_end(void);                                  /* before `to` is given back */
/* car = the real one: P_CAR(). driver = his three letters. time 0 = none */
s32 prim_global(s32 track, Best *to);                     /* fills `to`, gives the real car, -1 = none */
s32 prim_car(s32 track, s32 car, Best *to);               /* fills `to`, gives the time */
Pair *prim_pair(const u8 *driver, s32 track, s32 car);    /* all of it, 0 = this driver is not here */
s32 prim_personal(const u8 *driver, s32 track, s32 car);
s32 prim_laps(const u8 *driver, s32 track, s32 car);
s32 prim_all_laps(const u8 *driver, s32 track, s32 car);  /* track -1 or car -1: over all of them, those from before these records too */
s32 prim_block_laps(const Block *b, const u8 *driver, s32 track, s32 car);      /* the same, from a block that was read (0 = none) */
u32 prim_time(const u8 *driver, s32 track, s32 car);
