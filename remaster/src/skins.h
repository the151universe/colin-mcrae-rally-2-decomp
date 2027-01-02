/* skins.h — the cars: 0-20 the game's, from 21 on ours (tools/nostre.py); which are one car in several colours, and the Panda's two.
 * The game's data say it: the four Focus, the four Lancer and the three Integrale drive and measure the same (one base model).
 * Its yellow is not another car: other colour tables in the same file.
 * In a record goes the CAR, never the paint: so a 14 or a 6 found in one was written by a disc of before 27/12, when the Panda and the
 * Terios sat there. car_of() reads any number found in a record, or a column of our table, as the car it is today. */
#pragma once
#include "records.h"
s32 first_of(s32 car);                       /* its first paint: the car, whatever its colour */
s32 car_of(s32 record);
s32 column_of(s32 record);                   /* where its laps are in our table */
CarRec *rec_best(s32 track, s32 record);     /* that place, on a track */
s32 func_8001C074(s32 car);                  /* base model: base_of() */
#define OUR_TEXT 0x400                       /* a text number the game does not have: + car = the name of one of ours */
#define NAME_OF(car) ((car) < CARS ? 0x98 + (car) : OUR_TEXT + (car))      /* the menus' line of text with a car's name */
s32 skin_of(const u8 *key);                  /* 1 = this driver's Panda is the yellow one */
s32 bike_of(const u8 *key);                  /* this driver's Ancillotti: 0 yellow, 1 blue, 2 red. Beside the Panda's in the same byte, bits 4 and 5 */
void skin_set(const u8 *key, s32 keep, s32 it);
