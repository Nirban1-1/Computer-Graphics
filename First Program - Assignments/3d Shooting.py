from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

import math
import random
import time

# -----------------------------
# Template constants (kept)
# -----------------------------
WINDOW_W, WINDOW_H = 1000, 800
fovY = 120
GRID_LENGTH = 600

# -----------------------------
# Game tuning parameters
# -----------------------------
PLAYER_MOVE_STEP = 50.0
GUN_ROT_STEP_DEG = 30.0

BULLET_SPEED = 150.0
BULLET_SIZE = 16.0
BULLET_MAX_DIST = GRID_LENGTH * 2.2

ENEMY_COUNT = 5
ENEMY_SPEED = 20.0
ENEMY_BASE_R = 28.0
ENEMY_PULSE_AMPL = 10.0
ENEMY_PULSE_SPEED = 4.0  # radians/sec

PLAYER_HIT_R = 26.0
ENEMY_TOUCH_DAMAGE_COOLDOWN = 0.5  # sec

MAX_MISSES = 10
START_LIFE = 5

# Cheat mode
CHEAT_AUTO_FIRE_COOLDOWN = 0.20
CHEAT_MAX_AIM_DEG_PER_FRAME = 10.0
CHEAT_LOS_DEG = 12.0

# Fire only when aim is accurate (prevents wasting bullets)
AIM_EPS_DEG = 3.0

# NEW: if bullet crosses boundary, lose life
BOUNDARY_LIFE_PENALTY = 1

# -----------------------------
# Utility math
# -----------------------------
def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def deg_to_rad(d):
    return d * math.pi / 180.0

def rad_to_deg(r):
    return r * 180.0 / math.pi

def wrap_angle_deg(a):
    while a > 180:
        a -= 360
    while a < -180:
        a += 360
    return a

def dist2(ax, ay, bx, by):
    dx = ax - bx
    dy = ay - by
    return dx*dx + dy*dy

def rand_spawn_pos(margin=80):
    x = random.uniform(-GRID_LENGTH + margin, GRID_LENGTH - margin)
    y = random.uniform(-GRID_LENGTH + margin, GRID_LENGTH - margin)
    return x, y

def bullet_out_of_bounds(b):
    # Arena boundary is +/- GRID_LENGTH
    return abs(b.x) > GRID_LENGTH or abs(b.y) > GRID_LENGTH

# -----------------------------
# HUD text (from template)
# -----------------------------
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_W, 0, WINDOW_H)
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

# -----------------------------
# Entities
# -----------------------------
class Player:
    def __init__(self):
        self.x, self.y = 0.0, 0.0
        self.gun_angle_deg = 0.0
        self.dead_pose = False

    def forward_dir(self):
        a = deg_to_rad(self.gun_angle_deg)
        return math.cos(a), math.sin(a)

    def move_forward(self, step):
        dx, dy = self.forward_dir()
        nx = self.x + dx * step
        ny = self.y + dy * step
        self.x = clamp(nx, -GRID_LENGTH + 30, GRID_LENGTH - 30)
        self.y = clamp(ny, -GRID_LENGTH + 30, GRID_LENGTH - 30)

    def rotate_gun(self, delta_deg):
        self.gun_angle_deg = wrap_angle_deg(self.gun_angle_deg + delta_deg)

    def draw(self, gameover=False):
        glPushMatrix()
        glTranslatef(self.x, self.y, 0)

        if gameover:
            glRotatef(90, 0, 1, 0)

        glColor3f(0.6, 0.6, 0.6)
        glPushMatrix()
        glTranslatef(0, 0, 35)
        glScalef(1.0, 0.6, 1.4)
        glutSolidCube(50)
        glPopMatrix()

        glColor3f(0.1, 0.1, 0.1)
        glPushMatrix()
        glTranslatef(0, 0, 80)
        glutSolidSphere(20, 16, 16)
        glPopMatrix()

        glColor3f(0.1, 0.2, 0.8)
        for lx in (-12, 12):
            glPushMatrix()
            glTranslatef(lx, 0, 0)
            glRotatef(-90, 1, 0, 0)
            gluCylinder(gluNewQuadric(), 10, 8, 50, 10, 6)
            glPopMatrix()

        glColor3f(0.9, 0.8, 0.7)
        for ax in (-30, 30):
            glPushMatrix()
            glTranslatef(ax, 0, 55)
            glRotatef(-90, 1, 0, 0)
            gluCylinder(gluNewQuadric(), 7, 6, 35, 10, 6)
            glPopMatrix()

        glPushMatrix()
        glTranslatef(0, 0, 55)
        glRotatef(self.gun_angle_deg, 0, 0, 1)
        glColor3f(0.2, 0.2, 0.2)
        glTranslatef(45, 0, 0)
        glScalef(1.6, 0.25, 0.25)
        glutSolidCube(40)
        glPopMatrix()

        glPopMatrix()

class Bullet:
    def __init__(self, x, y, angle_deg):
        self.x, self.y = x, y
        self.angle_deg = angle_deg
        self.dist_travel = 0.0
        self.alive = True

    def update(self, dt):
        a = deg_to_rad(self.angle_deg)
        vx, vy = math.cos(a), math.sin(a)
        step = BULLET_SPEED * dt
        self.x += vx * step
        self.y += vy * step
        self.dist_travel += step
        if self.dist_travel > BULLET_MAX_DIST:
            self.alive = False

    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, 20)
        glColor3f(1, 1, 0)
        glutSolidCube(BULLET_SIZE)
        glPopMatrix()

class Enemy:
    def __init__(self):
        self.respawn()

    def respawn(self):
        self.x, self.y = rand_spawn_pos()
        self.phase = random.uniform(0, math.pi * 2)

    def radius(self, t):
        return ENEMY_BASE_R + ENEMY_PULSE_AMPL * math.sin(self.phase + t * ENEMY_PULSE_SPEED)

    def update(self, dt, player):
        dx = player.x - self.x
        dy = player.y - self.y
        d = math.sqrt(dx*dx + dy*dy) + 1e-6
        ux, uy = dx / d, dy / d
        self.x = clamp(self.x + ux * ENEMY_SPEED * dt, -GRID_LENGTH + 20, GRID_LENGTH - 20)
        self.y = clamp(self.y + uy * ENEMY_SPEED * dt, -GRID_LENGTH + 20, GRID_LENGTH - 20)

    def draw(self, t):
        r = max(10.0, self.radius(t))
        glPushMatrix()
        glTranslatef(self.x, self.y, 25)
        glColor3f(1, 0, 0)
        glutSolidSphere(r, 16, 16)
        glColor3f(0.2, 0.0, 0.0)
        glTranslatef(0, 0, r * 0.65)
        glutSolidSphere(r * 0.55, 14, 14)
        glPopMatrix()

# -----------------------------
# Game state
# -----------------------------
class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        self.player = Player()
        self.bullets = []
        self.enemies = [Enemy() for _ in range(ENEMY_COUNT)]

        self.life = START_LIFE
        self.score = 0
        self.missed = 0
        self.gameover = False

        self.cheat_mode = False
        self.cheat_gun_follow = False
        self.camera_first_person = False
        self.cam_height = 500.0
        self.cam_orbit_angle_deg = 45.0

        self.last_time = time.time()
        self.last_touch_time = 0.0
        self.last_cheat_fire = 0.0

        self.cheat_pending = False

    def fire_bullet(self):
        if self.gameover:
            return
        dx, dy = self.player.forward_dir()
        sx = self.player.x + dx * 70
        sy = self.player.y + dy * 70
        self.bullets.append(Bullet(sx, sy, self.player.gun_angle_deg))

    # -------------------------
    # Cheat: line-of-sight + targeting
    # -------------------------
    def _enemy_angle_deg_from_player(self, e):
        px, py = self.player.x, self.player.y
        ang = math.atan2(e.y - py, e.x - px)
        return rad_to_deg(ang)

    def _is_enemy_in_los(self, e):
        target_deg = self._enemy_angle_deg_from_player(e)
        diff = wrap_angle_deg(target_deg - self.player.gun_angle_deg)
        return abs(diff) <= CHEAT_LOS_DEG

    def _pick_best_visible_enemy(self):
        px, py = self.player.x, self.player.y
        best = None
        best_d2 = None
        for e in self.enemies:
            if self._is_enemy_in_los(e):
                d2 = dist2(px, py, e.x, e.y)
                if best is None or d2 < best_d2:
                    best = e
                    best_d2 = d2
        return best

    def _aim_towards(self, target_deg):
        diff = wrap_angle_deg(target_deg - self.player.gun_angle_deg)
        step = clamp(diff, -CHEAT_MAX_AIM_DEG_PER_FRAME, CHEAT_MAX_AIM_DEG_PER_FRAME)
        self.player.rotate_gun(step)

    def _cheat_update(self, now):
        px, py = self.player.x, self.player.y

        nearest = None
        nearest_d2 = None
        for e in self.enemies:
            d2 = dist2(px, py, e.x, e.y)
            if nearest is None or d2 < nearest_d2:
                nearest = e
                nearest_d2 = d2

        if nearest is not None:
            self._aim_towards(self._enemy_angle_deg_from_player(nearest))

        if self.cheat_pending:
            return

        visible = self._pick_best_visible_enemy()
        if visible is None:
            return

        target_deg = self._enemy_angle_deg_from_player(visible)
        aim_diff = wrap_angle_deg(target_deg - self.player.gun_angle_deg)

        if abs(aim_diff) <= AIM_EPS_DEG and (now - self.last_cheat_fire) >= CHEAT_AUTO_FIRE_COOLDOWN:
            self.fire_bullet()
            self.last_cheat_fire = now
            self.cheat_pending = True

    def update(self):
        now = time.time()
        dt = now - self.last_time
        self.last_time = now
        t = now

        if self.gameover:
            return

        if self.cheat_mode:
            self._cheat_update(now)

        # bullets update
        for b in self.bullets:
            b.update(dt)

        # bullets: boundary-cross => lose life + counts as missed
        alive_bullets = []
        for b in self.bullets:
            if b.alive:
                if bullet_out_of_bounds(b):
                    # NEW: boundary penalty
                    b.alive = False
                    self.life -= BOUNDARY_LIFE_PENALTY
                    self.missed += 1
                    if self.cheat_mode and self.cheat_pending:
                        self.cheat_pending = False
                else:
                    alive_bullets.append(b)
            else:
                # died by max distance
                self.missed += 1
                if self.cheat_mode and self.cheat_pending:
                    self.cheat_pending = False
        self.bullets = alive_bullets

        # enemies update
        for e in self.enemies:
            e.update(dt, self.player)

        enemy_radii = [max(10.0, e.radius(t)) for e in self.enemies]

        # bullet-enemy hit
        for b in self.bullets:
            if not b.alive:
                continue
            for i, e in enumerate(self.enemies):
                r = enemy_radii[i]
                if dist2(b.x, b.y, e.x, e.y) <= (r * r):
                    b.alive = False
                    self.score += 1
                    e.respawn()
                    enemy_radii[i] = max(10.0, e.radius(t))
                    if self.cheat_mode and self.cheat_pending:
                        self.cheat_pending = False
                    break

        self.bullets = [b for b in self.bullets if b.alive]

        # player-enemy touch
        if (now - self.last_touch_time) >= ENEMY_TOUCH_DAMAGE_COOLDOWN:
            for i, e in enumerate(self.enemies):
                r = enemy_radii[i]
                touch_r = r + PLAYER_HIT_R
                if dist2(self.player.x, self.player.y, e.x, e.y) <= (touch_r * touch_r):
                    self.life -= 1
                    self.last_touch_time = now
                    e.respawn()
                    enemy_radii[i] = max(10.0, e.radius(t))
                    break

        if self.life <= 0 or self.missed >= MAX_MISSES:
            self.gameover = True
            self.player.dead_pose = True

    # -------------------------
    # Camera
    # -------------------------
    def camera_pos_lookat(self):
        if not self.camera_first_person:
            a = deg_to_rad(self.cam_orbit_angle_deg)
            r = 720.0
            cx = math.cos(a) * r
            cy = math.sin(a) * r
            cz = self.cam_height
            return (cx, cy, cz), (0.0, 0.0, 0.0)

        dx, dy = self.player.forward_dir()

        follow_strength = 1.0
        if self.cheat_mode and self.cheat_gun_follow:
            follow_strength = 1.6

        camx = self.player.x - dx * (70.0 * follow_strength)
        camy = self.player.y - dy * (70.0 * follow_strength)
        camz = 95.0

        lookx = self.player.x + dx * 200.0
        looky = self.player.y + dy * 200.0
        lookz = 65.0

        return (camx, camy, camz), (lookx, looky, lookz)

    # -------------------------
    # Render
    # -------------------------
    def draw_grid(self):
        step = 60
        half = GRID_LENGTH
        z = 0

        glBegin(GL_QUADS)
        for x in range(-half, half, step):
            for y in range(-half, half, step):
                if ((x // step) + (y // step)) % 2 == 0:
                    glColor3f(0.7, 0.5, 0.95)
                else:
                    glColor3f(1.0, 1.0, 1.0)
                glVertex3f(x, y, z)
                glVertex3f(x + step, y, z)
                glVertex3f(x + step, y + step, z)
                glVertex3f(x, y + step, z)
        glEnd()

        wall_h = 160
        wall_t = 16

        glColor3f(0.0, 1.0, 0.0)
        self.draw_wall(half, -half, 0, wall_t, 2*half, wall_h)
        glColor3f(0.0, 0.0, 1.0)
        self.draw_wall(-half - wall_t, -half, 0, wall_t, 2*half, wall_h)
        glColor3f(0.0, 1.0, 1.0)
        self.draw_wall(-half, half, 0, 2*half, wall_t, wall_h)
        glColor3f(0.0, 0.2, 0.6)
        self.draw_wall(-half, -half - wall_t, 0, 2*half, wall_t, wall_h)

    def draw_wall(self, x, y, z, w, h, wall_h):
        x0, x1 = x, x + w
        y0, y1 = y, y + h
        z0, z1 = z, z + wall_h
        glBegin(GL_QUADS)
        glVertex3f(x0, y0, z0); glVertex3f(x1, y0, z0); glVertex3f(x1, y0, z1); glVertex3f(x0, y0, z1)
        glVertex3f(x0, y1, z0); glVertex3f(x1, y1, z0); glVertex3f(x1, y1, z1); glVertex3f(x0, y1, z1)
        glVertex3f(x0, y0, z0); glVertex3f(x0, y1, z0); glVertex3f(x0, y1, z1); glVertex3f(x0, y0, z1)
        glVertex3f(x1, y0, z0); glVertex3f(x1, y1, z0); glVertex3f(x1, y1, z1); glVertex3f(x1, y0, z1)
        glVertex3f(x0, y0, z1); glVertex3f(x1, y0, z1); glVertex3f(x1, y1, z1); glVertex3f(x0, y1, z1)
        glEnd()

    def render(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        glViewport(0, 0, WINDOW_W, WINDOW_H)

        (cx, cy, cz), (lx, ly, lz) = self.camera_pos_lookat()

        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(fovY, WINDOW_W / float(WINDOW_H), 0.1, 2000)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        gluLookAt(cx, cy, cz, lx, ly, lz, 0, 0, 1)

        self.draw_grid()

        now = time.time()
        for e in self.enemies:
            e.draw(now)
        for b in self.bullets:
            b.draw()
        self.player.draw(gameover=self.gameover)

        draw_text(10, 770, f"Player Life Remaining: {self.life}")
        draw_text(10, 740, f"Game Score: {self.score}")
        draw_text(10, 710, f"Player Bullet Missed: {self.missed}")
        draw_text(10, 680, f"Cheat Mode: {'ON' if self.cheat_mode else 'OFF'}")

        if self.gameover:
            draw_text(400, 770, "GAME OVER")
            draw_text(360, 740, "Press R to Restart")

        glutSwapBuffers()

# -----------------------------
# Global game instance
# -----------------------------
game = Game()

# -----------------------------
# Input handlers (template-compatible)
# -----------------------------
def keyboardListener(key, x, y):
    k = key.lower()

    if k == b'r':
        game.reset()
        return

    if k == b'c':
        game.cheat_mode = not game.cheat_mode
        if not game.cheat_mode:
            game.cheat_gun_follow = False
            game.cheat_pending = False
        return

    if k == b'v':
        if game.cheat_mode:
            game.cheat_gun_follow = not game.cheat_gun_follow
        return

    if game.gameover:
        return

    if k == b'w':
        game.player.move_forward(PLAYER_MOVE_STEP)
    elif k == b's':
        game.player.move_forward(-PLAYER_MOVE_STEP)
    elif k == b'a':
        game.player.rotate_gun(+GUN_ROT_STEP_DEG)
    elif k == b'd':
        game.player.rotate_gun(-GUN_ROT_STEP_DEG)

def specialKeyListener(key, x, y):
    if key == GLUT_KEY_UP:
        game.cam_height = clamp(game.cam_height + 20, 120, 1200)
    elif key == GLUT_KEY_DOWN:
        game.cam_height = clamp(game.cam_height - 20, 120, 1200)
    elif key == GLUT_KEY_LEFT:
        game.cam_orbit_angle_deg -= 4
    elif key == GLUT_KEY_RIGHT:
        game.cam_orbit_angle_deg += 4

def mouseListener(button, state, x, y):
    if state != GLUT_DOWN:
        return
    if button == GLUT_LEFT_BUTTON:
        game.fire_bullet()
    elif button == GLUT_RIGHT_BUTTON:
        game.camera_first_person = not game.camera_first_person

def idle():
    game.update()
    glutPostRedisplay()

def showScreen():
    game.render()

def initGL():
    glClearColor(0, 0, 0, 1)
    glEnable(GL_DEPTH_TEST)

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_W, WINDOW_H)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Bullet Frenzy - 3D")

    initGL()

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    glutMainLoop()

if __name__ == "__main__":
    main()
