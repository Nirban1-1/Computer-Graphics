"""
Hill Climb Racing: Physics-Based Driving Game
"""

import math
import random
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

WIN_W, WIN_H = 1200, 700

cam_dist = 500.0
cam_height = 200.0
cam_angle = 0.4

GRAVITY = 900.0
GROUND_Y = 150

vehicles = [
    {"name": "Jeep",  "power": 2500, "brake": 1800, "mass": 1.0, "wb": 80, "wr": 22, "color": (0.8, 0.2, 0.1)},
    {"name": "Bike",  "power": 2800, "brake": 1400, "mass": 0.6, "wb": 60, "wr": 18, "color": (0.1, 0.5, 0.9)},
    {"name": "Truck", "power": 3500, "brake": 2200, "mass": 1.5, "wb": 100, "wr": 28, "color": (0.2, 0.6, 0.2)},
    {"name": "Buggy", "power": 3000, "brake": 2000, "mass": 0.8, "wb": 70, "wr": 24, "color": (0.9, 0.6, 0.1)},
]

maps = [
    {"name": "Hilly Grasslands", "traction": 1.0,  "amp": 100, "freq": 400, "color": (0.3, 0.7, 0.3), "sky": (0.5, 0.8, 1.0)},
    {"name": "Desert",           "traction": 0.85, "amp": 150, "freq": 350, "color": (0.9, 0.8, 0.5), "sky": (1.0, 0.85, 0.6)},
    {"name": "Arctic",           "traction": 0.60, "amp": 80,  "freq": 450, "color": (0.9, 0.95, 1.0), "sky": (0.7, 0.85, 0.95)},
]

cur_vehicle = 0
cur_map = 0
unlocked = [True, False, False, False]

up_engine = 0
up_suspension = 0
up_tires = 0
up_fuel = 0

coins = 0
best_dist = 0.0

fuel_max = 100.0
fuel = fuel_max

car_x = 100.0
car_y = 200.0
car_vx = 0.0
car_vy = 0.0
car_angle = 0.0
car_angular_vel = 0.0
wheel_rot = 0.0

gas = False
brake = False

cheat_on = False
cheat_fuel = False
cheat_power = False

game_over = False
last_time = 0
seed = 12345

coin_list = []
fuel_list = []
spawn_x = 0.0

msg = ""
msg_timer = 0.0

cam_x = 0.0
cam_y = 0.0


def get_ground(x):
    m = maps[cur_map]
    h = m["amp"]
    w = m["freq"]
    y = GROUND_Y
    y += h * math.sin(x / w * 2.0)
    y += h * 0.5 * math.sin(x / (w * 0.5) * 2.0 + seed % 100)
    y += h * 0.3 * math.sin(x / (w * 0.3) * 2.0 + (seed * 7) % 100)
    y += h * 0.15 * math.sin(x / (w * 0.15) * 2.0)
    return max(50, y)


def get_slope(x):
    return math.atan2(get_ground(x + 2) - get_ground(x - 2), 4)


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_W, 0, WIN_H)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def on_key(key, mx, my):
    global gas, brake, cheat_on, cheat_fuel, cheat_power
    global cur_vehicle, cur_map, unlocked, coins
    global up_engine, up_suspension, up_tires, up_fuel
    global fuel_max, fuel, car_x, car_y, car_vx, car_vy, car_angle, car_angular_vel
    global game_over, coin_list, fuel_list, spawn_x, seed, last_time
    global msg, msg_timer

    if key in (b'w', b'W'):
        gas = True
        brake = False
    if key in (b's', b'S'):
        brake = True
        gas = False
    if key == b' ':
        gas = brake = False

    if key in (b'm', b'M'):
        cur_map = (cur_map + 1) % len(maps)
        msg = f"Map: {maps[cur_map]['name']}"
        msg_timer = 2.0

    if key in (b'c', b'C'):
        cheat_on = not cheat_on
        if not cheat_on:
            cheat_fuel = cheat_power = False
        msg = f"Cheat: {'ON' if cheat_on else 'OFF'}"
        msg_timer = 2.0

    if key in (b'v', b'V') and cheat_on:
        cheat_fuel = not cheat_fuel
        msg = f"Unlimited Fuel: {'ON' if cheat_fuel else 'OFF'}"
        msg_timer = 2.0

    if key in (b'p', b'P') and cheat_on:
        cheat_power = not cheat_power
        msg = f"Power Boost: {'ON' if cheat_power else 'OFF'}"
        msg_timer = 2.0

    if key in (b'1', b'2', b'3', b'4'):
        idx = int(key.decode()) - 1
        if unlocked[idx]:
            cur_vehicle = idx
            msg = f"Vehicle: {vehicles[idx]['name']}"
            msg_timer = 2.0
        else:
            cost = 200 * (idx + 1)
            if cheat_on or coins >= cost:
                if not cheat_on: coins -= cost
                unlocked[idx] = True
                cur_vehicle = idx
                msg = f"Unlocked: {vehicles[idx]['name']}"
                msg_timer = 2.0
            else:
                msg = f"Need {cost} coins"
                msg_timer = 2.0

    if key in (b'e', b'E') and up_engine < 5:
        cost = 100 * (up_engine + 1)
        if cheat_on or coins >= cost:
            if not cheat_on: coins -= cost
            up_engine += 1
            msg = f"Engine Lv{up_engine}"
            msg_timer = 2.0

    if key in (b'u', b'U') and up_suspension < 5:
        cost = 80 * (up_suspension + 1)
        if cheat_on or coins >= cost:
            if not cheat_on: coins -= cost
            up_suspension += 1
            msg = f"Suspension Lv{up_suspension}"
            msg_timer = 2.0

    if key in (b't', b'T') and up_tires < 5:
        cost = 90 * (up_tires + 1)
        if cheat_on or coins >= cost:
            if not cheat_on: coins -= cost
            up_tires += 1
            msg = f"Tires Lv{up_tires}"
            msg_timer = 2.0

    if key in (b'f', b'F') and up_fuel < 5:
        cost = 120 * (up_fuel + 1)
        if cheat_on or coins >= cost:
            if not cheat_on: coins -= cost
            up_fuel += 1
            fuel_max = 100 + 20 * up_fuel
            msg = f"Fuel Tank Lv{up_fuel}"
            msg_timer = 2.0

    if key in (b'r', b'R'):
        car_x = 100.0
        car_y = get_ground(100) + 50
        car_vx = car_vy = 0
        car_angle = car_angular_vel = 0
        fuel = fuel_max
        game_over = False
        coin_list = []
        fuel_list = []
        spawn_x = 0
        seed = random.randint(1, 100000)
        last_time = 0
        msg = "GO!"
        msg_timer = 1.5


def on_key_up(key, mx, my):
    global gas, brake
    if key in (b'w', b'W'):
        gas = False
    if key in (b's', b'S'):
        brake = False


def on_special(key, mx, my):
    global gas, brake, cam_dist, cam_height, cam_angle
    if key == GLUT_KEY_UP:
        gas = True
        brake = False
    if key == GLUT_KEY_DOWN:
        brake = True
        gas = False
    if key == GLUT_KEY_LEFT:
        cam_angle -= 0.15
    if key == GLUT_KEY_RIGHT:
        cam_angle += 0.15
    if key == GLUT_KEY_PAGE_UP:
        cam_dist = min(1000, cam_dist + 30)
    if key == GLUT_KEY_PAGE_DOWN:
        cam_dist = max(200, cam_dist - 30)


def on_special_up(key, mx, my):
    global gas, brake
    if key == GLUT_KEY_UP:
        gas = False
    if key == GLUT_KEY_DOWN:
        brake = False


def on_mouse(btn, state, mx, my):
    global gas, brake
    if btn == GLUT_LEFT_BUTTON:
        gas = (state == GLUT_DOWN)
        if gas:
            brake = False
    if btn == GLUT_RIGHT_BUTTON:
        brake = (state == GLUT_DOWN)
        if brake:
            gas = False


def update():
    global last_time, car_x, car_y, car_vx, car_vy, car_angle, car_angular_vel, wheel_rot
    global fuel, coins, best_dist, game_over
    global cam_x, cam_y
    global coin_list, fuel_list, spawn_x, msg_timer

    now = glutGet(GLUT_ELAPSED_TIME)
    if last_time == 0:
        last_time = now
        glutPostRedisplay()
        return

    dt = (now - last_time) / 1000.0
    last_time = now
    dt = min(dt, 0.03)

    if msg_timer > 0:
        msg_timer -= dt

    if game_over:
        glutPostRedisplay()
        return

    v = vehicles[cur_vehicle]
    m = maps[cur_map]

    if cheat_fuel:
        fuel = fuel_max

    wb = v["wb"]
    front_x = car_x + wb/2 * math.cos(car_angle)
    front_y = car_y + wb/2 * math.sin(car_angle)
    rear_x = car_x - wb/2 * math.cos(car_angle)
    rear_y = car_y - wb/2 * math.sin(car_angle)

    ground_front = get_ground(front_x)
    ground_rear = get_ground(rear_x)
    ground_center = get_ground(car_x)

    wr = v["wr"]
    on_ground = (front_y - wr <= ground_front + 5) or (rear_y - wr <= ground_rear + 5)

    terrain_angle = math.atan2(ground_front - ground_rear, wb)

    traction = min(1.2, m["traction"] * (1 + 0.08 * up_tires))

    engine_force = 0
    if gas and fuel > 0:
        power_mult = 2.0 if cheat_power else 1.0
        engine_force = v["power"] * (1 + 0.2 * up_engine) * power_mult / v["mass"]
        if not cheat_fuel:
            fuel -= (0.8 + abs(car_vx) * 0.002) * dt
            fuel = max(0, fuel)

    brake_force = v["brake"] * (1 + 0.15 * up_engine) / v["mass"] if brake else 0

    if on_ground:
        slope = terrain_angle
        car_vx += engine_force * traction * math.cos(slope) * dt
        car_vx -= GRAVITY * math.sin(slope) * dt * 0.8

        if brake:
            if car_vx > 0:
                car_vx = max(0, car_vx - brake_force * dt)
            else:
                car_vx = min(0, car_vx + brake_force * dt)

        car_vx *= (1 - 0.5 * dt)

        angle_diff = terrain_angle - car_angle
        spring = 15.0 + 3.0 * up_suspension
        damping = 8.0 + 1.5 * up_suspension
        car_angular_vel += (angle_diff * spring - car_angular_vel * damping) * dt
        car_angle += car_angular_vel * dt

        target_y = ground_center + wr + 5
        if car_y < target_y:
            car_y = target_y
            car_vy = 0
        else:
            car_vy -= GRAVITY * dt * 0.3
            car_y += car_vy * dt
            if car_y < target_y:
                car_y = target_y
                car_vy = 0
    else:
        car_vy -= GRAVITY * dt
        car_y += car_vy * dt

        if gas:
            car_angular_vel -= 2.0 * dt
        if brake:
            car_angular_vel += 2.0 * dt
        car_angular_vel *= 0.98
        car_angle += car_angular_vel * dt

        if car_y - wr < ground_center:
            car_y = ground_center + wr + 5
            car_vy = 0

    car_x += car_vx * dt

    if car_x < 50:
        car_x = 50
        car_vx = max(0, car_vx)

    car_vx = max(-200, min(400, car_vx))
    wheel_rot += car_vx * dt * 0.1

    if not cheat_on and (car_angle > 1.5 or car_angle < -1.5):
        game_over = True

    if fuel <= 0 and abs(car_vx) < 5 and not cheat_fuel:
        game_over = True

    dist = (car_x - 100) / 50
    if dist > best_dist:
        best_dist = dist

    while spawn_x < car_x + 1500:
        rng = random.Random(seed + int(spawn_x))
        sx = spawn_x + rng.uniform(50, 150)
        ground_at_sx = get_ground(sx)
        sy = ground_at_sx + rng.uniform(25, 60)
        if rng.random() < 0.7:
            coin_list.append([sx, sy])
        if rng.random() < 0.15:
            fy = ground_at_sx + rng.uniform(30, 70)
            fuel_list.append([sx, fy])
        spawn_x += 150

    new_coins = []
    for cx, cy in coin_list:
        if cx < car_x - 200:
            continue
        dx = abs(cx - car_x)
        dy = abs(cy - car_y)
        if dx < 60 and dy < 80:
            coins += 1
        else:
            new_coins.append([cx, cy])
    coin_list = new_coins

    new_fuel = []
    for fx, fy in fuel_list:
        if fx < car_x - 200:
            continue
        dx = abs(fx - car_x)
        dy = abs(fy - car_y)
        if dx < 60 and dy < 80:
            fuel = min(fuel_max, fuel + 30)
        else:
            new_fuel.append([fx, fy])
    fuel_list = new_fuel

    cam_x += (car_x - 350 - cam_x) * 5 * dt
    cam_y += (car_y - 200 - cam_y) * 3 * dt

    glutPostRedisplay()


def draw_sky():
    m = maps[cur_map]
    glDisable(GL_DEPTH_TEST)
    glBegin(GL_QUADS)
    glColor3f(m["sky"][0], m["sky"][1], m["sky"][2])
    glVertex3f(cam_x - 500, 1000, -500)
    glVertex3f(cam_x + WIN_W + 500, 1000, -500)
    glColor3f(m["sky"][0] * 1.3, m["sky"][1] * 1.2, m["sky"][2])
    glVertex3f(cam_x + WIN_W + 500, -200, -500)
    glVertex3f(cam_x - 500, -200, -500)
    glEnd()
    glEnable(GL_DEPTH_TEST)


def draw_terrain():
    m = maps[cur_map]
    step = 15
    start = int(cam_x / step) * step - 200
    end = int((cam_x + WIN_W + 800) / step) * step
    depth = 250

    glBegin(GL_QUADS)
    for i in range(start, end, step):
        x0, x1 = i, i + step
        y0, y1 = get_ground(x0), get_ground(x1)
        shade = 1.0 - ((i // step) % 2) * 0.08
        glColor3f(m["color"][0] * shade, m["color"][1] * shade, m["color"][2] * shade)
        glVertex3f(x0, y0, depth)
        glVertex3f(x1, y1, depth)
        glVertex3f(x1, y1, -depth)
        glVertex3f(x0, y0, -depth)
    glEnd()

    glBegin(GL_QUADS)
    for i in range(start, end, step):
        x0, x1 = i, i + step
        y0, y1 = get_ground(x0), get_ground(x1)
        glColor3f(m["color"][0] * 0.7, m["color"][1] * 0.7, m["color"][2] * 0.7)
        glVertex3f(x0, y0, depth)
        glVertex3f(x1, y1, depth)
        glVertex3f(x1, -150, depth)
        glVertex3f(x0, -150, depth)
    glEnd()

    glBegin(GL_QUADS)
    for i in range(start, end, step):
        x0, x1 = i, i + step
        y0, y1 = get_ground(x0), get_ground(x1)
        glColor3f(m["color"][0] * 0.5, m["color"][1] * 0.5, m["color"][2] * 0.5)
        glVertex3f(x0, y0, -depth)
        glVertex3f(x1, y1, -depth)
        glVertex3f(x1, -150, -depth)
        glVertex3f(x0, -150, -depth)
    glEnd()

    glColor3f(m["color"][0] * 0.35, m["color"][1] * 0.35, m["color"][2] * 0.35)
    glBegin(GL_QUADS)
    glVertex3f(start, -150, depth)
    glVertex3f(end, -150, depth)
    glVertex3f(end, -150, -depth)
    glVertex3f(start, -150, -depth)
    glEnd()

    glColor3f(0.22, 0.22, 0.22)
    glBegin(GL_QUADS)
    for i in range(start, end, step):
        x0, x1 = i, i + step
        y0, y1 = get_ground(x0), get_ground(x1)
        road_w = 100
        glVertex3f(x0, y0 + 3, road_w)
        glVertex3f(x1, y1 + 3, road_w)
        glVertex3f(x1, y1 + 3, -road_w)
        glVertex3f(x0, y0 + 3, -road_w)
    glEnd()

    glColor3f(0.9, 0.9, 0.1)
    glBegin(GL_QUADS)
    for i in range(start, end, step * 3):
        x0, x1 = i, i + step
        y0, y1 = get_ground(x0), get_ground(x1)
        glVertex3f(x0, y0 + 5, 2)
        glVertex3f(x1, y1 + 5, 2)
        glVertex3f(x1, y1 + 5, -2)
        glVertex3f(x0, y0 + 5, -2)
    glEnd()


def draw_collectibles():
    t = glutGet(GLUT_ELAPSED_TIME) / 1000.0

    for cx, cy in coin_list:
        if cam_x - 100 < cx < cam_x + WIN_W + 200:
            glPushMatrix()
            glTranslatef(cx, cy, 0)
            glRotatef(t * 120, 0, 1, 0)
            glColor3f(1.0, 0.85, 0.0)
            gluSphere(gluNewQuadric(), 15, 12, 12)
            glColor3f(0.95, 0.7, 0.0)
            gluSphere(gluNewQuadric(), 10, 10, 10)
            glPopMatrix()

    for fx, fy in fuel_list:
        if cam_x - 100 < fx < cam_x + WIN_W + 200:
            glPushMatrix()
            glTranslatef(fx, fy, 0)
            glColor3f(0.2, 0.85, 0.2)
            glScalef(0.7, 1.0, 0.7)
            glutSolidCube(25)
            glColor3f(0.9, 0.1, 0.1)
            glTranslatef(0, 16, 0)
            glScalef(0.7, 0.4, 0.7)
            glutSolidCube(18)
            glPopMatrix()


def draw_single_wheel(wr):
    glColor3f(0.1, 0.1, 0.1)
    glPushMatrix()
    glScalef(1, 1, 0.4)
    gluCylinder(gluNewQuadric(), wr, wr, wr * 0.8, 16, 2)
    glPopMatrix()
    
    glColor3f(0.12, 0.12, 0.12)
    glPushMatrix()
    glTranslatef(0, 0, wr * 0.3)
    gluSphere(gluNewQuadric(), wr * 0.9, 12, 8)
    glPopMatrix()
    
    glColor3f(0.5, 0.75, 1.0)
    glPushMatrix()
    glTranslatef(0, 0, wr * 0.35)
    gluSphere(gluNewQuadric(), wr * 0.5, 12, 8)
    glPopMatrix()
    
    glColor3f(0.9, 0.95, 1.0)
    glPushMatrix()
    glTranslatef(0, 0, wr * 0.45)
    gluSphere(gluNewQuadric(), wr * 0.15, 8, 6)
    glPopMatrix()
    
    glColor3f(0.95, 0.95, 1.0)
    glPushMatrix()
    glTranslatef(0, 0, wr * 0.4)
    glScalef(0.08, 0.8, 0.05)
    glutSolidCube(wr)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, 0, wr * 0.4)
    glScalef(0.8, 0.08, 0.05)
    glutSolidCube(wr)
    glPopMatrix()


def draw_car():
    v = vehicles[cur_vehicle]
    col = v["color"]
    wb = v["wb"]
    wr = v["wr"]

    glPushMatrix()
    glTranslatef(car_x, car_y, 0)
    glRotatef(car_angle * 57.3, 0, 0, 1)

    if cur_vehicle == 0: # JEEP
        glColor3f(col[0], col[1], col[2])
        glPushMatrix()
        glTranslatef(0, 12, 0)
        glScalef(1.8, 0.4, 0.8)
        glutSolidCube(wb)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(wb * 0.5, 8, 0)
        glScalef(0.5, 0.3, 0.75)
        glutSolidCube(wb)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(-wb * 0.55, 15, 0)
        glScalef(0.4, 0.5, 0.75)
        glutSolidCube(wb)
        glPopMatrix()
        glColor3f(0.15, 0.15, 0.15)
        glPushMatrix()
        glTranslatef(wb * 0.2, 35, 0)
        glRotatef(-15, 0, 0, 1)
        glScalef(0.08, 0.7, 0.7)
        glutSolidCube(wb)
        glPopMatrix()
        glColor3f(0.7, 0.85, 1.0)
        glPushMatrix()
        glTranslatef(wb * 0.18, 33, 0)
        glRotatef(-15, 0, 0, 1)
        glScalef(0.04, 0.55, 0.55)
        glutSolidCube(wb)
        glPopMatrix()
        glColor3f(0.1, 0.1, 0.1)
        for z in [wb * 0.35, -wb * 0.35]:
            glPushMatrix()
            glTranslatef(-wb * 0.25, 40, z)
            glScalef(0.06, 0.6, 0.06)
            glutSolidCube(wb)
            glPopMatrix()
        glPushMatrix()
        glTranslatef(-wb * 0.25, 55, 0)
        glScalef(0.06, 0.06, 0.8)
        glutSolidCube(wb)
        glPopMatrix()
        glColor3f(0.6, 0.4, 0.25)
        glPushMatrix()
        glTranslatef(-wb * 0.05, 30, 0)
        glScalef(0.3, 0.45, 0.4)
        glutSolidCube(wb)
        glPopMatrix()
        glColor3f(0.9, 0.7, 0.55)
        glPushMatrix()
        glTranslatef(wb * 0.0, 48, 0)
        gluSphere(gluNewQuadric(), wb * 0.18, 12, 12)
        glPopMatrix()
        glColor3f(0.85, 0.15, 0.1)
        glPushMatrix()
        glTranslatef(wb * 0.05, 55, 0)
        glScalef(0.35, 0.15, 0.35)
        glutSolidCube(wb)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(wb * 0.15, 52, 0)
        glScalef(0.2, 0.05, 0.3)
        glutSolidCube(wb)
        glPopMatrix()
        glColor3f(0.2, 0.2, 0.2)
        glPushMatrix()
        glTranslatef(wb * 0.72, 10, 0)
        glScalef(0.1, 0.25, 0.5)
        glutSolidCube(wb)
        glPopMatrix()
        glColor3f(1.0, 1.0, 0.8)
        for z in [wb * 0.22, -wb * 0.22]:
            glPushMatrix()
            glTranslatef(wb * 0.73, 18, z)
            gluSphere(gluNewQuadric(), 5, 8, 8)
            glPopMatrix()

    elif cur_vehicle == 1: # BIKE
        glColor3f(col[0], col[1], col[2])
        glPushMatrix()
        glTranslatef(0, 15, 0)
        glScalef(1.2, 0.2, 0.2)
        glutSolidCube(wb)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(wb*0.3, 25, 0)
        glRotatef(-30, 0, 0, 1)
        glScalef(0.1, 0.6, 0.1)
        glutSolidCube(wb)
        glPopMatrix()
        glColor3f(0.1, 0.1, 0.1)
        glPushMatrix()
        glTranslatef(wb*0.25, 45, 0)
        glScalef(0.4, 0.05, 0.6)
        glutSolidCube(wb)
        glPopMatrix()
        glColor3f(0.9, 0.7, 0.55)
        glPushMatrix()
        glTranslatef(-wb*0.1, 45, 0)
        gluSphere(gluNewQuadric(), wb*0.15, 12, 12)
        glPopMatrix()
        glColor3f(0.1, 0.1, 0.9)
        glPushMatrix()
        glTranslatef(-wb*0.1, 52, 0)
        glScalef(0.2, 0.1, 0.2)
        glutSolidCube(wb)
        glPopMatrix()

    elif cur_vehicle == 2: # TRUCK
        glColor3f(col[0], col[1], col[2])
        glPushMatrix()
        glTranslatef(wb*0.3, 25, 0)
        glScalef(0.6, 0.6, 0.9)
        glutSolidCube(wb)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(-wb*0.2, 10, 0)
        glScalef(1.4, 0.2, 0.9)
        glutSolidCube(wb)
        glPopMatrix()
        glColor3f(0.7, 0.85, 1.0)
        glPushMatrix()
        glTranslatef(wb*0.55, 35, 0)
        glScalef(0.1, 0.3, 0.7)
        glutSolidCube(wb)
        glPopMatrix()
        glColor3f(0.9, 0.7, 0.55)
        glPushMatrix()
        glTranslatef(wb*0.2, 35, 0)
        gluSphere(gluNewQuadric(), wb*0.15, 12, 12)
        glPopMatrix()

    elif cur_vehicle == 3: # BUGGY
        glColor3f(col[0], col[1], col[2])
        glPushMatrix()
        glTranslatef(0, 8, 0)
        glScalef(1.5, 0.2, 0.9)
        glutSolidCube(wb)
        glPopMatrix()
        glColor3f(0.1, 0.1, 0.1)
        for z in [wb*0.4, -wb*0.4]:
            glPushMatrix()
            glTranslatef(0, 20, z)
            glScalef(1.2, 0.05, 0.05)
            glutSolidCube(wb)
            glPopMatrix()
        glPushMatrix()
        glTranslatef(wb*0.5, 20, 0)
        glScalef(0.05, 0.05, 0.8)
        glutSolidCube(wb)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(-wb*0.5, 20, 0)
        glScalef(0.05, 0.05, 0.8)
        glutSolidCube(wb)
        glPopMatrix()
        glColor3f(0.9, 0.7, 0.55)
        glPushMatrix()
        glTranslatef(-wb*0.1, 25, 0)
        gluSphere(gluNewQuadric(), wb*0.15, 12, 12)
        glPopMatrix()

    # WHEELS
    if cur_vehicle == 1: # BIKE (2 wheels)
        wheel_pos = [(wb*0.5, -3, 0), (-wb*0.5, -3, 0)]
        for wx, wy, wz in wheel_pos:
            glPushMatrix()
            glTranslatef(wx, wy, wz)
            glRotatef(90, 0, 1, 0)
            glRotatef(wheel_rot * 57.3, 0, 0, 1)
            draw_single_wheel(wr)
            glPopMatrix()
    else: # 4 wheels
        glPushMatrix()
        glTranslatef(wb * 0.45, -3, wb * 0.45)
        glRotatef(-90, 1, 0, 0)
        glRotatef(wheel_rot * 57.3, 0, 0, 1)
        draw_single_wheel(wr)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(wb * 0.45, -3, -wb * 0.45)
        glRotatef(90, 1, 0, 0)
        glRotatef(-wheel_rot * 57.3, 0, 0, 1)
        draw_single_wheel(wr)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(-wb * 0.5, -3, wb * 0.45)
        glRotatef(-90, 1, 0, 0)
        glRotatef(wheel_rot * 57.3, 0, 0, 1)
        draw_single_wheel(wr)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(-wb * 0.5, -3, -wb * 0.45)
        glRotatef(90, 1, 0, 0)
        glRotatef(-wheel_rot * 57.3, 0, 0, 1)
        draw_single_wheel(wr)
        glPopMatrix()

    if cur_vehicle != 1: # Fenders for 4-wheelers
        glColor3f(col[0] * 0.9, col[1] * 0.9, col[2] * 0.9)
        for wx in [wb * 0.45, -wb * 0.5]:
            glPushMatrix()
            glTranslatef(wx, 15, 0)
            glScalef(0.35, 0.25, 1.0)
            glutSolidCube(wb)
            glPopMatrix()

    glPopMatrix()


def draw_hud():
    dist = (car_x - 100) / 50
    c_val = "9999" if cheat_on else str(coins)
    draw_text(15, WIN_H - 30, f"{maps[cur_map]['name']} | {vehicles[cur_vehicle]['name']}")
    draw_text(15, WIN_H - 55, f"Distance: {dist:.0f}m   Best: {best_dist:.0f}m   Coins: {c_val}")
    draw_text(15, WIN_H - 80, f"Fuel: {fuel:.0f}/{fuel_max:.0f}   Speed: {abs(car_vx):.0f}")
    draw_text(15, 35, "W=Gas S=Brake R=Restart M=Map | Arrows=Camera")

    if msg_timer > 0:
        draw_text(WIN_W/2 - 80, WIN_H/2 + 100, msg, GLUT_BITMAP_TIMES_ROMAN_24)

    if game_over:
        draw_text(WIN_W/2 - 100, WIN_H/2, "GAME OVER", GLUT_BITMAP_TIMES_ROMAN_24)
        draw_text(WIN_W/2 - 80, WIN_H/2 - 35, "Press R to restart")


def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(55, WIN_W / WIN_H, 10, 4000)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    eye_x = car_x - cam_dist * math.cos(cam_angle) * 0.6
    eye_y = car_y + cam_dist * 0.7
    eye_z = cam_dist * math.sin(cam_angle) + 200
    
    look_x = car_x + 100
    look_y = car_y + 30
    look_z = 0
    
    gluLookAt(eye_x, eye_y, eye_z, look_x, look_y, look_z, 0, 1, 0)

    draw_sky()
    draw_terrain()
    draw_collectibles()
    draw_car()
    draw_hud()

    glutSwapBuffers()


def main():
    global car_y
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIN_W, WIN_H)
    glutInitWindowPosition(50, 50)
    glutCreateWindow(b"Hill Climb Racing")

    glEnable(GL_DEPTH_TEST)
    glClearColor(0.5, 0.8, 1.0, 1.0)

    car_y = get_ground(100) + 50

    glutDisplayFunc(display)
    glutIdleFunc(update)
    glutKeyboardFunc(on_key)
    glutKeyboardUpFunc(on_key_up)
    glutSpecialFunc(on_special)
    glutSpecialUpFunc(on_special_up)
    glutMouseFunc(on_mouse)

    glutMainLoop()


if __name__ == "__main__":
    main()
