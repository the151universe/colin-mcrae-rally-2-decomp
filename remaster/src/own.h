/* own.h — the knobs of our cars: the table is in src/moto_porta.c, who reads it in src/panda.c */
#pragma once
typedef struct { u16 pull, weight, limit; } Engine;      /* weight in kilograms, less 120; limit = its highest speed, 0x1000 = 1: the top speed, in the last gear */
/* the knobs, one line a car (0x10000 = 1) */
typedef struct {
    Engine engine[2];                        /* the player's; the computer's (they corner with a grip of their own: only this makes them slow) */
    u16 grab;                                /* how much of the sideways speed goes at every step (30 a second) */
    u16 most;                                /* and at most this much: 0xA3D = 1 m/s */
    u16 calm;                                /* how much of the turning the tyres gave it goes at every step: only the steering turns it */
    u16 road;                                /* the ground its wheels feel, whatever is under them; 0 = what is there. A car with its own ground
                                              * never slides, not even with the handbrake; without, the handbrake sets it free */
} Own;
extern const Own own[];
