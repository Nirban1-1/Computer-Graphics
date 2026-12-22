from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import sys

# Game state variables
player_pos = [0, 0, 0]
player_angle = 0
player_lives = 5
score = 0
bullets_missed = 0
game_over = False
cheat_mode = False
auto_follow = False
first_person_mode = False

# Camera variables
camera_pos = [0, 500, 500]
camera_angle = 0
fovY = 120
GRID_LENGTH = 600

# Game objects
enemies = []
bullets = []
last_shot_time = 0
shot_delay = 500  # milliseconds

class Enemy:
    def __init__(self):
        self.x = random.randint(-GRID_LENGTH//2, GRID_LENGTH//2)
        self.y = random.randint(-GRID_LENGTH//2, GRID_LENGTH//2)
        self.z = 0
        self.size = 1.0
        self.growing = True
        self.speed = random.uniform(0.5, 2.0)
        
    def update(self):
        # Move toward player
        dx = player_pos[0] - self.x
        dy = player_pos[1] - self.y
        dist = math.sqrt(dx*dx + dy*dy)
        if dist > 0:
            self.x += (dx/dist) * self.speed
            self.y += (dy/dist) * self.speed
        
        # Pulsing size effect
        if self.growing:
            self.size += 0.01
            if self.size >= 1.2:
                self.growing = False
        else:
            self.size -= 0.01
            if self.size <= 0.8:
                self.growing = True
        
        # Check collision with player
        if dist < 30 and not game_over:
            self.hit_player()
    
    def hit_player(self):
        global player_lives, game_over
        # Respawn enemy
        self.x = random.randint(-GRID_LENGTH//2, GRID_LENGTH//2)
        self.y = random.randint(-GRID_LENGTH//2, GRID_LENGTH//2)
        
        player_lives -= 1
        if player_lives <= 0:
            game_over = True
    
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glScalef(self.size, self.size, self.size)
        
        # Main body (red)
        glColor3f(1, 0, 0)
        glutSolidSphere(15, 20, 20)
        
        # Head/upper part (darker red)
        glTranslatef(0, 0, 20)
        glColor3f(0.7, 0, 0)
        glutSolidSphere(10, 20, 20)
        
        glPopMatrix()

class Bullet:
    def __init__(self, x, y, z, angle):
        self.x = x
        self.y = y
        self.z = z + 20  # Start slightly above gun
        self.speed = 10.0
        self.angle = angle
        self.dx = math.sin(math.radians(angle)) * self.speed
        self.dy = math.cos(math.radians(angle)) * self.speed
        self.dz = 0
        self.distance_traveled = 0
        self.max_distance = 500
    
    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.z += self.dz
        self.distance_traveled += self.speed
        
        # Check if bullet is out of bounds
        if (abs(self.x) > GRID_LENGTH or abs(self.y) > GRID_LENGTH or 
            self.distance_traveled > self.max_distance):
            return False
        
        # Check collision with enemies
        for enemy in enemies:
            dx = self.x - enemy.x
            dy = self.y - enemy.y
            dz = self.z - enemy.z
            dist = math.sqrt(dx*dx + dy*dy + dz*dz)
            
            if dist < 25:  # Collision detected
                global score
                score += 10
                # Respawn enemy
                enemy.x = random.randint(-GRID_LENGTH//2, GRID_LENGTH//2)
                enemy.y = random.randint(-GRID_LENGTH//2, GRID_LENGTH//2)
                return False
        
        return True
    
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glColor3f(1, 1, 0)  # Yellow bullets
        glutSolidCube(5)
        glPopMatrix()

def init_game():
    global enemies, player_pos, player_angle, player_lives, score, bullets_missed, game_over
    player_pos = [0, 0, 0]
    player_angle = 0
    player_lives = 5
    score = 0
    bullets_missed = 0
    game_over = False
    
    # Initialize enemies
    enemies = []
    for _ in range(5):
        enemies.append(Enemy())
    
    # Clear bullets
    bullets.clear()

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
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

def draw_player():
    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], player_pos[2])
    glRotatef(-player_angle, 0, 0, 1)
    
    if game_over:
        # Player lies down when game over
        glRotatef(90, 1, 0, 0)
    
    # Head (sphere)
    glColor3f(1, 1, 0)  # Yellow
    glutSolidSphere(20, 20, 20)
    
    # Torso (cuboid)
    glTranslatef(0, 0, -30)
    glColor3f(0, 0, 1)  # Blue
    glutSolidCube(40)
    
    # Arms (cylinders)
    glPushMatrix()
    glTranslatef(30, 0, -10)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 5, 5, 60, 10, 10)
    glPopMatrix()
    
    # Gun (cuboid)
    glTranslatef(35, 0, -10)
    glColor3f(0.5, 0.5, 0.5)  # Gray
    glutSolidCube(15)
    
    glPopMatrix()

def draw_grid():
    # Draw the grid floor
    glBegin(GL_QUADS)
    glColor3f(0.2, 0.2, 0.2)  # Dark gray
    
    for i in range(-GRID_LENGTH, GRID_LENGTH, 50):
        for j in range(-GRID_LENGTH, GRID_LENGTH, 50):
            glVertex3f(i, j, 0)
            glVertex3f(i+50, j, 0)
            glVertex3f(i+50, j+50, 0)
            glVertex3f(i, j+50, 0)
    glEnd()
    
    # Draw boundaries
    glColor3f(0.5, 0.5, 0.5)
    glLineWidth(2.0)
    glBegin(GL_LINES)
    # Horizontal lines
    for x in [-GRID_LENGTH, GRID_LENGTH]:
        glVertex3f(x, -GRID_LENGTH, 0)
        glVertex3f(x, GRID_LENGTH, 0)
    # Vertical lines
    for y in [-GRID_LENGTH, GRID_LENGTH]:
        glVertex3f(-GRID_LENGTH, y, 0)
        glVertex3f(GRID_LENGTH, y, 0)
    glEnd()

def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    if first_person_mode:
        # First person view from player's perspective
        look_x = player_pos[0] + math.sin(math.radians(player_angle)) * 100
        look_y = player_pos[1] + math.cos(math.radians(player_angle)) * 100
        gluLookAt(player_pos[0], player_pos[1], player_pos[2] + 50,
                 look_x, look_y, player_pos[2] + 50,
                 0, 0, 1)
    else:
        # Third person view
        cam_x = camera_pos[0] * math.cos(math.radians(camera_angle))
        cam_y = camera_pos[1] * math.sin(math.radians(camera_angle))
        gluLookAt(cam_x, cam_y, camera_pos[2],
                 player_pos[0], player_pos[1], player_pos[2] + 30,
                 0, 0, 1)

def keyboardListener(key, x, y):
    global player_pos, player_angle, cheat_mode, auto_follow, game_over
    
    key = key.decode('utf-8').lower()
    
    if game_over and key == 'r':
        init_game()
        return
    
    if key == 'w':  # Move forward
        player_pos[0] += math.sin(math.radians(player_angle)) * 10
        player_pos[1] += math.cos(math.radians(player_angle)) * 10
    elif key == 's':  # Move backward
        player_pos[0] -= math.sin(math.radians(player_angle)) * 10
        player_pos[1] -= math.cos(math.radians(player_angle)) * 10
    elif key == 'a':  # Rotate left
        player_angle += 5
    elif key == 'd':  # Rotate right
        player_angle -= 5
    elif key == 'c':  # Toggle cheat mode
        cheat_mode = not cheat_mode
    elif key == 'v' and cheat_mode:  # Toggle auto follow only in cheat mode
        auto_follow = not auto_follow

def specialKeyListener(key, x, y):
    global camera_pos, camera_angle
    
    if key == GLUT_KEY_UP:
        camera_pos[2] += 10
    elif key == GLUT_KEY_DOWN:
        camera_pos[2] -= 10
    elif key == GLUT_KEY_LEFT:
        camera_angle += 5
    elif key == GLUT_KEY_RIGHT:
        camera_angle -= 5

def mouseListener(button, state, x, y):
    global last_shot_time
    
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN and not game_over:
        current_time = glutGet(GLUT_ELAPSED_TIME)
        if current_time - last_shot_time > shot_delay:
            # Fire bullet in direction player is facing
            bullets.append(Bullet(player_pos[0], player_pos[1], player_pos[2], player_angle))
            last_shot_time = current_time
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        global first_person_mode
        first_person_mode = not first_person_mode

def update_game():
    global bullets_missed
    
    if game_over:
        return
    
    # Update enemies
    for enemy in enemies:
        enemy.update()
    
    # Update bullets
    bullets_to_remove = []
    for i, bullet in enumerate(bullets):
        if not bullet.update():
            bullets_to_remove.append(i)
    
    # Remove bullets that hit or went out of bounds
    for i in sorted(bullets_to_remove, reverse=True):
        bullets.pop(i)
        bullets_missed += 1
    
    # Check game over conditions
    if bullets_missed >= 10:
        global game_over
        game_over = True
    
    # Cheat mode - auto rotate and fire
    if cheat_mode:
        global player_angle
        player_angle -= 2  # Auto rotate
        
        # Auto fire when enemy is in line of sight
        current_time = glutGet(GLUT_ELAPSED_TIME)
        if current_time - last_shot_time > shot_delay:
            for enemy in enemies:
                # Simple line of sight check
                angle_to_enemy = math.degrees(math.atan2(enemy.x - player_pos[0], 
                                                      enemy.y - player_pos[1]))
                if abs(angle_to_enemy - player_angle) < 15:  # Within 15 degrees
                    bullets.append(Bullet(player_pos[0], player_pos[1], player_pos[2], player_angle))
                    last_shot_time = current_time
                    break

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    
    setupCamera()
    
    # Draw game elements
    draw_grid()
    draw_player()
    
    for enemy in enemies:
        enemy.draw()
    
    for bullet in bullets:
        bullet.draw()
    
    # Display game info
    draw_text(10, 770, f"Player Life Remaining: {player_lives}")
    draw_text(10, 740, f"Game Score: {score}")
    draw_text(10, 710, f"Player Bullet Missed: {bullets_missed}")
    
    if cheat_mode:
        draw_text(10, 680, "CHEAT MODE: ON", GLUT_BITMAP_HELVETICA_12)
    
    if game_over:
        draw_text(400, 400, "GAME OVER! Press R to restart", GLUT_BITMAP_TIMES_ROMAN_24)
    
    glutSwapBuffers()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Bullet Frenzy - 3D Game")
    
    glEnable(GL_DEPTH_TEST)
    
    init_game()
    
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(update_game)
    
    glutMainLoop()

if __name__ == "__main__":
    main()