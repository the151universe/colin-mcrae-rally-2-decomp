/* lap.c — a lap is done: counted, and offered as a record. After corner.c, in the place of GAME/800F70C4: arcade only. */
#include "skins.h"
s32 func_80022A00(s32 car, s32 driver);      /* the game's own track record */

static void count(const u8 *name, u32 car, s32 track) {
    s32 i, k;
    for (i = 0; i < DRIVERS; i++) {
        Laps *l = &RECS->laps[i];
        if (!l->name[0]) for (k = 0; k < 3; k++) l->name[k] = name[k];
        for (k = 0; k < 3 && l->name[k] == name[k]; k++) ;
        if (k < 3) continue;
        car = column_of(car);
        if (l->car[car] < 0xFFFF) l->car[car]++;
        if (l->track[track] < 0xFFFF) l->track[track]++;
        return;
    }
}

/* in the place of 80022A00, at every lap of an arcade race by a player */
s32 rec_lap(s32 car, s32 driver) {
    s32 mine = func_80022A00(car, driver);
    u32 *result = func_8001EF04(driver);
    s32 track = D_80050584.group * 3 + D_80050584.race;
    s32 model = rec_car(driver);
    rec_new[car] = 0;
    if ((u32)track < TRACKS) {
        count(func_8001E2B4(driver), model, track);
        rec_new[car] = offer(track, model, result[8], func_8001E2B4(driver), func_8001EA9C(driver), today(RECS->today));
        func_8001CB9C();                     /* a counted lap is worth saving too */
    }
    return mine;
}

/* a ninth arcade track (group 2, race 2): the sky's table has 8 names (GAME/8005C81C copies 8 words and reads the ninth from what lies after them).
 * In the place of the two calls that ask group and race there: the first one's name is read, and where the file's name is written the ninth
 * gets its own (TRACKS/<NINTH_SKY>.HZB, which the disc builder adds). */
u8 func_80020ED8(void); u8 func_80020EE8(void);
static s32 ninth(void) { return func_80020ED8() == 2 && func_80020EE8() == 2; }
s32 sky_group(void) { return ninth() ? 0 : func_80020ED8(); }
s32 sky_race(void) { return ninth() ? 0 : func_80020EE8(); }
#ifndef NINTH_SKY
#define NINTH_SKY ""
#endif
void sky_file(u8 *to, const u8 *format, const u8 *folder, const u8 *name) { func_800264A0(to, format, folder, ninth() ? (const u8 *)NINTH_SKY : name); }

/* the loading screen (GAME/80067FA4) takes the track's name from a table of 8 lines of text, copied onto its stack: for the ninth it read what lay after
 * them, and the game fell (27/12, time trial). In the place of its call for that line of text */
#ifndef NINTH_NAME
#define NINTH_NAME ""
#endif
const u8 *track_name(s32 line) { return ninth() ? (const u8 *)NINTH_NAME : func_80034044(line); }
