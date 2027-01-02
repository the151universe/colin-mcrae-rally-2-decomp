/* moto.c — the two-wheeler. The physics keeps a car's four corners, set close together: the machine can stand. What is drawn is turned after every step (GAME/800A183C puts the body and the
 * wheels in the scene): it leans into the bend as much as the bend pulls, and lifts the front wheel round the rear one when it speeds up hard. The four wheels sit two and two on the middle line;
 * one of each pair is not drawn. It is piece 11 of the bike's car file (tools/disco.py), and runs at MOTO_AT once read (src/moto_porta.c). */
#include "game.h"
typedef struct { s32 x, y, z; } Vec;
typedef struct { s32 m[3][3]; Vec t; } Mtx;
typedef struct { u8 p[0x48]; Mtx m; u8 q[0x3D]; u8 shown; } Node;
typedef struct { Vec at, turn; } Pose;
typedef struct {
    u8 p0[0x1CC]; Vec size, half, lever[8]; u8 p1[0x2A4 - 0x244]; Vec pos; u8 p2[0x31C - 0x2B0]; Vec ahead, up, side; u8 p3[0x3C4 - 0x340]; Vec going; Vec before, spin; u8 p4b[0x448 - 0x3E8]; Vec ground;
    u8 p4[0x6D8 - 0x454]; Node *chassis, *body, *wheel[4]; Mtx *real, *sprung; u8 p5[0x70C - 0x6F8]; s32 reach; u8 p6[0x718 - 0x710]; s32 roof[3]; u8 p7[8]; s32 speed;
    u8 p8[0xAC8 - 0x730]; u8 down; u8 p9[0xB19 - 0xAC9]; u8 rolling; u8 pA[0xB20 - 0xB1A];
} Car;
extern Car *D_800D7064;
extern Pose D_800DE5E8[][4];
s32 func_80015140(s32, s32);
s32 func_800166F8(const Vec *, const Vec *);
s32 func_80016768(const Vec *);
void func_800166BC(Vec *, const Vec *, s32);
void func_80016578(Vec *, const Vec *, const Vec *);
typedef struct { Vec was; s32 lean, up, lat, pull, state, time; } Ride;      /* one for each place of the race: 36 bytes; also read by the tests */
#define RIDE ((Ride *)(MOTO_AT + MOTO_SIZE))
#define LONG 0x20000                            /* the footprint, metres: 2.00 x 1.10 x 0.70 */
#define HIGH 0x1199A
#define WIDE 0xB333
#define BASE 0xB000                             /* half way between the wheels, and their radius: as in modelli/ancillotti */
#define RADIUS 0x5800
#define M(a, b) func_80015140(a, b)
#define G 857                                   /* 1 g in one step: 0x10000 = 25 m/s, 30 steps a second */
#define MOST_LEAN 0x10000                       /* 45 degrees */
#define MOST_UP 0x9400                          /* 30 degrees */
#define PULLS 0x11000                           /* the pull that lifts it: 1.06 g. Less, and it lifts too often */
#define HELD 12                                 /* steps, 30 a second, it must last: the start and the hardest ways out of a bend */
#define LETS_GO 0x1600                          /* below this it comes down, and may rise again */

static void mix(Vec *o, const Vec *a, s32 k, const Vec *b, s32 h) { o->x = M(a->x, k) + M(b->x, h); o->y = M(a->y, k) + M(b->y, h); o->z = M(a->z, k) + M(b->z, h); }
static void turn(Vec *a, Vec *b, s32 tan) {     /* a goes towards b by the angle that has this tangent, b away from a */
    Vec one = { 0x10000, tan, 0 }, x = *a, y = *b;
    s32 c = (s32)(0x7FFFFFFFu / (u32)(func_80016768(&one) >> 1)) , s;
    s = M(c, tan);
    mix(a, &x, c, &y, s); mix(b, &y, c, &x, -s);
}
static s32 near(s32 now, s32 to, s32 most) { s32 d = to - now; return now + (d > most ? most : d < -most ? -most : d); }

static void shape(Car *c) {
    static const s8 way[8][3] = { {1,-1,1}, {1,-1,-1}, {-1,-1,1}, {-1,-1,-1}, {1,1,1}, {1,1,-1}, {-1,1,1}, {-1,1,-1} };
    s32 i;
    c->size.x = LONG; c->size.y = HIGH; c->size.z = WIDE;
    c->half.x = LONG / 2; c->half.y = HIGH / 2; c->half.z = WIDE / 2;
    for (i = 0; i < 8; i++) { c->lever[i].x = way[i][0] * c->half.x; c->lever[i].y = way[i][1] * c->half.y; c->lever[i].z = way[i][2] * c->half.z; }
    c->reach = func_80016768(&c->half);
    c->roof[0] = c->roof[1] = 0x3000; c->roof[2] = 0x1000;
}

/* knocked over (GAME/80087A40 takes over a car that rolls): this machine is put on its wheels again where it is, and goes on */
static void stand(Car *c) {
    Vec v;
    s32 k = func_800166F8(&c->ahead, &c->ground);
    v.x = c->ahead.x - M(c->ground.x, k); v.y = c->ahead.y - M(c->ground.y, k); v.z = c->ahead.z - M(c->ground.z, k);
    k = func_80016768(&v);
    if (k < 0x1000 || c->ground.y < 0x8000) return;
    c->up = c->ground;
    func_800166BC(&c->ahead, &v, k);
    func_80016578(&v, &c->ahead, &c->up); func_800166BC(&c->side, &v, func_80016768(&v));
    c->spin.x = c->spin.z = 0; c->rolling = 0;
}

void moto_after(s16 *list, s16 n) {
    s32 who = *list;
    Car *c = &D_800D7064[who];
    Ride *r = RIDE + who;
    Vec f, u, s, t, a;
    Mtx m;
    s32 i, lat, pull, to;
    shape(c);
    if (c->rolling) stand(c);
    a.x = c->going.x - r->was.x; a.y = c->going.y - r->was.y; a.z = c->going.z - r->was.z;
    r->was = c->going;
    lat = func_800166F8(&a, &c->side) * (0x10000 / G); pull = func_800166F8(&a, &c->ahead) * (0x10000 / G);
    if (c->down < 3 || c->speed < 0x1000) lat = 0;
    if (lat > 0x18000) lat = 0x18000;
    if (lat < -0x18000) lat = -0x18000;
    if (pull > 0x18000) pull = 0x18000;
    if (pull < -0x18000) pull = -0x18000;
    r->lat += (lat - r->lat) / 4; r->pull += (pull - r->pull) / 4;
    to = r->lat > MOST_LEAN ? MOST_LEAN : r->lat < -MOST_LEAN ? -MOST_LEAN : r->lat;
    r->lean = near(r->lean, to, 0xC00);
    /* the wheelie: 0 ready, 1 up, 2 going down and not again until the pull has been let go */
    if (r->state == 0) { if (r->pull <= PULLS || c->down < 3) r->time = 0; else if (++r->time >= HELD && c->speed < 0xE000) { r->state = 1; r->time = 0; } }
    else if (r->state == 1) { if (++r->time > 42 || r->pull < LETS_GO) r->state = 2; }
    else if (r->pull < LETS_GO && r->up == 0) r->state = 0;
    r->up = r->state == 1 ? near(r->up, MOST_UP, 0xC00) : near(r->up, 0, 0x900);

    f = c->ahead; u = c->up; s = c->side;
    turn(&u, &s, r->lean);
    a = f;
    turn(&f, &u, r->up);
    /* the ground under the middle, then round the rear wheel's foot, then up to where the model hangs from (two radii) */
    mix(&t, &c->up, -c->half.y, &c->up, c->sprung->t.y - c->real->t.y);
    t.x += c->pos.x + M(f.x - a.x, BASE) + M(u.x, 2 * RADIUS); t.y += c->pos.y + M(f.y - a.y, BASE) + M(u.y, 2 * RADIUS); t.z += c->pos.z + M(f.z - a.z, BASE) + M(u.z, 2 * RADIUS);
    m.m[0][0] = f.x; m.m[1][0] = f.y; m.m[2][0] = f.z;
    m.m[0][1] = u.x; m.m[1][1] = u.y; m.m[2][1] = u.z;
    m.m[0][2] = s.x; m.m[1][2] = s.y; m.m[2][2] = s.z;
    m.t = t;
    c->chassis->m = m; c->body->m = m;
    for (i = 0; i < 4; i++) {
        Pose *p = &D_800DE5E8[who][i];
        p->at.x = i < 2 ? BASE : -BASE; p->at.y = -RADIUS; p->at.z = 0;
        if (i & 1) c->wheel[i]->shown = 0;
    }
}
