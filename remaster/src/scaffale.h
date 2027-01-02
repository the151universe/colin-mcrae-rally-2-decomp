/* scaffale.h — part of ancora.c: what will be wanted from the disc, read before into memory, so that nothing waits for it. In a race the disc plays the music, and in the menus too: so it is read
 * during the countdown, five seconds from the lights to the start. 1. The files of the next race of Record Hunting, chosen then: "next".
 * 2. The two programs, the race's and the menus': he goes back, and he races again. A file that is not here, whatever the reason, is read from the disc as ever.
 * From SHELF up, above the working memory of 8 MB (src/resident.c memory()), nobody else is there: the race's program, the stack of src/sessanta.c, this table, the files. The menus' program finds no room
 * there: it takes a piece of the race's working memory, if the race leaves it (MARGIN), and gives it back as soon as another race is loaded. */
typedef struct { char name[44]; u32 at, size; } Book;
typedef struct { u32 magic; s32 want, have, reading; s32 given, missed; u32 quiet, was[4]; Book b[12];
    s32 game, menus; u32 at;                 /* the two programs: their size once they are wholly here; where the menus' is, 0 = no room was taken */
    s32 ghosts; u32 all, keep;               /* all the records as ghosts (src/tutti.c): 0 not asked yet, 1 the file is being read, 2 it is here, 3 nothing more to do; the file, for the countdown only; what stays for the race. Both in the race's working memory */ } Shelf;      /* have: those wholly here, the first ones; reading: A_BOOK, GAME, MENUS */
#define PROGRAM 0x8005AD9C                   /* where the programs run: OVR_LOAD in tools/disco.py */
#define GAME_ROOM 0xA3000                    /* 666,872 bytes, and whole blocks of the disc */
#define MENUS_ROOM 0x16A000                  /* 1.48 million bytes, and what our pages may still grow */
#define MARGIN 0x40000                       /* what the race keeps free beside it */
#define S ((Shelf *)(SHELF + GAME_ROOM + 0x1000))      /* before it the stack of src/sessanta.c (tools/disco.py) */
#define BOOKS (SHELF + GAME_ROOM + 0x1400)
enum { A_BOOK = 1, GAME, MENUS, GHOSTCARS };
#define ALL_ROOM 0x24000                     /* the file: 134 KB */
static s32 ghost_race(void);
static void own_finish(s32 give);            /* src/fantasma.h: a lap that waits in the race's working memory */
void all_begin(const void *read, void *keep); extern const s32 all_keep;      /* src/tutti.c, once its code is here: at ALL_AT. What stays: ALL_KEEP (tools/disco.py), the same number */

#define S_MAGIC 0x53434146
#define NEW_FILE 0x807FD000                  /* a new driver's file as it goes on the card, 8 KB: src/primati.c make() */
#define S_END 0x807AB000                     /* then the ghosts' part of the card and its laps (src/fantasma.h) and the tables of src/sessanta.c (tools/disco.py) */
#define LAST_START 350                       /* hundredths of the countdown: after this no file is begun, */
#define LAST_WAIT 440                        /* and the one being read is waited for: at 500 the music wants the disc */
extern s32 D_80054A78, D_80054B58; extern u8 D_80054A84[];
void *func_800342C0(void *to, const void *from); u8 *func_800257B4(u8 *name); s32 func_80033C78(void *file, const u8 *name);
s32 func_80025B34(const char *name, u32 to); s32 func_800259A4(void); void func_80025F74(void); void *func_80025C94(const char *name); void *func_80026D20(s32 size); void *func_800270E0(void *, s32 size);
void func_80019B00(void *at, s32 with, s32 size); void func_80039CBC(void); const char *func_8001BE44(void); const char *func_8001C028(s32 car); extern s32 D_80054A74; s32 func_8001C074(s32 car);
extern const u8 D_800D7E34[]; extern const char *const D_800D79C0[]; extern const char *const D_800D6AF0[]; extern const s32 D_8005ADD8[];      /* the sound of the ground, of the engine; the skies and which is whose */
_Static_assert(sizeof(Shelf) <= 0x400, "before the files");
extern u32 D_8001B1D4, D_8001B224;           /* SLUS/8001B0DC, which brings a program: its call of 80025B34; and the refreshes it waits for the two black bands, at least */
extern s32 D_80049A68, D_800499E8; extern u32 func_80034674[2];      /* 5 = nothing is being read; the program that runs, 4 = a race; the working memory, from and to */
extern u8 D_8004A028; void func_80027300(void *);      /* the disc is playing the music; gives memory back */
typedef struct Node { u32 size; struct Node *prev, *next; } Node;
extern Node *D_80049A84;                     /* what is taken of it, in order of place */
extern u32 D_80025EDC[];                     /* reads a file into new memory, waiting */
extern s32 D_800DA2AC;                       /* the countdown */
#ifndef NINTH_SKY
#define NINTH_SKY ""
#endif

static s32 alike(const char *a, const char *b) { while (*a && *a == *b) { a++; b++; } return *a == *b; }
static void want(const char *format, const void *name, s32 n) {
    Shelf *s = S;
    Book *b = &s->b[s->want];
    struct { u32 pos, size; } f;
    char is[60];
    u32 at = s->want ? b[-1].at + (b[-1].size + 0x7FF & ~0x7FF) : BOOKS;
    if (s->want >= 12) return;
    if (name) func_800264A0(is, format, name); else func_800264A0(is, format, n);
    if (s->want < s->have && alike(is, b->name)) { s->want++; return; }
    func_800342C0(D_80054A84, is);           /* the game looks for a file that is not there for ever: asked first */
    if (!func_80033C78(&f, func_800257B4(D_80054A84)) || !f.size || at + (f.size + 0x7FF & ~0x7FF) > S_END) return;
    if (s->have > s->want) s->have = s->want;
    func_800342C0(b->name, is);
    b->at = at; b->size = f.size;
    s->want++;
}
static void shelf_done(void) {
    Shelf *s = S;
    if (s->reading == A_BOOK) s->have++;
    else if (s->reading == GAME) s->game = D_80054A74;
    else if (s->reading == MENUS) s->menus = D_80054A74;
    else {                                   /* its code goes where it was made for */
        func_80019B4C((void *)ALL_AT, (const u8 *)s->all + 100, ((u32 *)s->all)[1]);
        code_new();
        all_begin((void *)s->all, (void *)s->keep);
        s->ghosts = 2;
    }
    s->reading = 0;
}
static void shelf_wait(void) {               /* the disc is free after this */
    if (S->magic != S_MAGIC || !S->reading) return;
    func_80025F74();
    shelf_done();
}
static void shelf_read(s32 what, const char *name, u32 to, s32 room) {
    struct { u32 pos, size; } f;
    func_800342C0(D_80054A84, name);
    if (!func_80033C78(&f, func_800257B4(D_80054A84)) || !f.size || (s32)f.size > room) return;
    S->reading = what;
    func_80025B34(name, to);
}
static void shelf_new(void) {
    if (S->magic == S_MAGIC) return;
    func_80019B00(S, 0, sizeof(Shelf));
    S->magic = S_MAGIC;
}
/* what the race's program says, in the race and, from its copy, in the menus */
static const void *said(const void *at) { return D_800499E8 != 4 && (u32)at >= PROGRAM && (u32)at < PROGRAM + GAME_ROOM ? (const u8 *)at - PROGRAM + SHELF : at; }
static const char *folder_of(s32 car) {      /* as GAME/8007EF0C */
    static char is[40];
    if (car < 20) func_800264A0(is, "%s\\cars%d\\%s", func_8001BE44(), car / 5 + 1, func_8001C028(car));
    else func_800264A0(is, "%s\\%s", func_8001BE44(), func_8001C028(car));
    return is;
}
static void shelf_for(s32 track, s32 car) {  /* the ones every race wants first: they stay */
    Shelf *s = S;
    const char *folder = folder_of(car);
    s->want = 0;
    want("\\CMR2\\effects.txb", 0, 0); want("\\CMR2\\font_gam.bfl", 0, 0); want("\\CMR2\\genglish.txt", 0, 0); want("\\CMR2\\Sounds\\co_eng.ppv", 0, 0);
    want("%sD1.BFL", folder, 0);
    if (D_80050584.players > 1) want("%sD1.BFL", folder_of(HUNT->cup & 2 ? HUNT->rides[1][cup_place(track)] : func_8001EA1C(1)), 0); else want("%sE3.BFL", folder, 0);      /* the other driver's, or the ghost's */
    want("\\CMR2\\Sounds\\%s.ppv", car == MOTO ? "anc" : said(*(const char *const *)said(&D_800D79C0[func_8001C074(car)])), 0);
    want("\\CMR2\\Sounds\\surf%d.ppv", 0, *(const u8 *)said(&D_800D7E34[track]));
    want("\\CMR2\\Tracks\\%s.hzb", track == TRACKS ? NINTH_SKY : said(*(const char *const *)said(&D_800D6AF0[*(const s32 *)said(&D_8005ADD8[track])])), 0);
    want("\\CMR2\\Tracks\\chall\\cha%.2d.btx", 0, track + 1); want("\\CMR2\\Tracks\\chall\\cha%.2d.bfl", 0, track + 1);
}
static s32 shelf_idle(void) {                /* the last file is here, and nothing is being read */
    Shelf *s = S;
    if (s->reading && !(func_800259A4() & 0xFF)) shelf_done();
    return !s->reading;
}
static s32 shelf_book(void) {                /* 0: every file of the next race is here */
    Shelf *s = S;
    if (s->have >= s->want) return 0;
    s->reading = A_BOOK; func_80025B34(s->b[s->have].name, s->b[s->have].at);
    return 1;
}
static u32 menus_room(void) {                /* 0: the race needs it all */
    Node *n;
    u32 from = func_80034674[0];
    for (n = D_80049A84; n; n = n->next) {
        if ((u32)n - from >= MENUS_ROOM + MARGIN) break;
        from = (u32)n + sizeof(Node) + n->size;
    }
    return (n || func_80034674[1] - from >= MENUS_ROOM + MARGIN) ? (u32)func_80026D20(MENUS_ROOM) : 0;
}
static void ghosts_gone(s32 whole) {         /* the file has said all it had to; whole: another race is being loaded, or the menus */
    Shelf *s = S;
    if (s->all) func_80027300((void *)s->all);
    s->all = 0;
    if (!whole) { s->ghosts = 3; return; }
    if (s->keep) func_80027300((void *)s->keep);
    s->keep = s->ghosts = 0;
}
static void shelf_tick(void) {               /* once a picture of the countdown, in every race */
    Shelf *s = S;
    shelf_new();
    if (!s->ghosts && !s->reading && ghost_race() && (!HUNT->watch || HUNT->watch & CLAUDIOS)) {      /* first of all: who is to be seen is chosen, and made, before the start. The menus' room before it, or it would not find so much in one piece */
        if (!s->at) s->at = menus_room();
        s->ghosts = 1;
        s->keep = (u32)func_80026D20(ALL_KEEP); s->all = (u32)func_80026D20(ALL_ROOM);
        if (s->keep && s->all) shelf_read(GHOSTCARS, "\\CMR2\\GHOSTCAR.BFL", s->all, ALL_ROOM);
        if (!s->reading) ghosts_gone(0);
        return;
    }
    if (s->reading && D_800DA2AC >= LAST_WAIT) { shelf_wait(); return; }
    if (!shelf_idle() || D_800DA2AC >= LAST_START || (HUNT->on && shelf_book())) return;
    if (!s->menus && (s->at || (s->at = menus_room()))) shelf_read(MENUS, "\\CMR2\\FRONTEND.OVR", s->at, MENUS_ROOM);
    else if (!s->game) shelf_read(GAME, "\\CMR2\\GAME.OVR", SHELF, GAME_ROOM);
}
/* With every file here the next race is ready in a third of a second: the loading screen and its bar would only flash, and each time the bar moves a picture is waited for. The screen stays black */
#define SCREEN ((u32 *)0x8006918C)
#define BAR ((u32 *)0x80067CE0)
void func_80025188(s32, s32, s32, s32);
static void shelf_quiet(s32 on) {
    Shelf *s = S;
    if (on && !s->quiet) {
        s->was[0] = SCREEN[0]; s->was[1] = SCREEN[1]; s->was[2] = BAR[0]; s->was[3] = BAR[1];
        SCREEN[0] = BAR[0] = 0x03E00008; SCREEN[1] = BAR[1] = 0;      /* jr ra */
    } else if (!on && s->quiet) {
        SCREEN[0] = s->was[0]; SCREEN[1] = s->was[1]; BAR[0] = s->was[2]; BAR[1] = s->was[3];
    }
    s->quiet = on ? 2 : 0;                   /* 2: and the race comes out of the black little by little, src/ancora.c */
    if (on) func_80025188(0, 0, 0, 0);       /* no blue behind the race: the loading screen puts it out */
    code_new();
}
static void *shelf_load(const char *name) {  /* in the place of SLUS/80025EDC */
    Shelf *s = S;
    void *p;
    s32 i;
    shelf_wait();
    if (s->magic == S_MAGIC && D_800499E8 == 4 && s->at) { func_80027300((void *)s->at); s->at = s->menus = 0; }      /* another race is being loaded: it has the whole memory */
    if (s->magic == S_MAGIC && D_800499E8 == 4) { ghosts_gone(1); own_finish(1); }
    if (s->magic == S_MAGIC) for (i = 0; i < s->have; i++) if (alike(s->b[i].name, name)) {
        Book *b = &s->b[i];
        func_80039CBC();
        s->given++;
        D_80054A78 = D_80054B58 = b->size;
        if (!(p = func_80026D20(b->size + 0x7FF & ~0x7FF))) return 0;
        func_80019B4C(p, (void *)b->at, b->size);
        func_800270E0(p, b->size);
        return p;
    }
    if (s->magic == S_MAGIC) s->missed++;
    p = func_80025C94(name);
    func_80025F74();
    func_800270E0(p, D_80054A78);
    return p;
}
/* in the place of 80025B34 inside SLUS/8001B0DC: a program is wanted, and everything of the one before has been given back. The menus' own file has this code in it, at this very place: it is written
 * over itself, as when the disc brings it; what must stay is in the table */
static s32 shelf_program(const char *name, u32 to) {
    Shelf *s = S;
    s32 menus = alike(name, "\\CMR2\\FRONTEND.OVR"), n = 0;
    u32 from;
    shelf_new(); shelf_wait(); own_finish(0);
    if (menus) n = s->menus; else if (alike(name, "\\CMR2\\GAME.OVR")) n = s->game;
    from = s->at;
    s->ghosts = s->all = s->keep = 0;
    s->at = s->menus = 0;                    /* only this once: its memory is given out again */
    s->quiet = 0;
    HUNT->dark = menus ? DARK : 0;
    D_8001B224 = 0x2C420000 | (menus && n ? 1 : 20);      /* back from a race it is black already */
    code_new();
    if (!n) return func_80025B34(name, to);
    func_80039CBC();
    func_80019B4C((void *)to, (void *)(menus ? from : SHELF), n + 3 & ~3);
    D_80049A68 = 5;
    if (!menus && HUNT->on && s->want && s->have == s->want) shelf_quiet(1);
    return n;
}
static void shelf_hooks(void) {              /* once a picture: they are lost only with the console switched off */
    if (D_8001B1D4 != CALL(func_80025B34)) return;
    D_8001B1D4 = CALL(shelf_program);
    D_80025EDC[0] = CALL(shelf_load) - 0x04000000;      /* j, not jal */
    D_80025EDC[1] = 0;
    code_new();
}
