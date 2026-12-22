from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

is_game_over = False
player_health = 5
player_score = 0
missed_shots = 0

view_position = (0, 500, 500)
view_rotation = 0
view_elevation = 500
view_mode = "third_person"

player_position = [0, 0, 0]
player_rotation = 0
player_dimension = 60

is_cheat_active = False
is_auto_aim_active = False
cheat_rotation = 0
cheat_counter = 0

field_of_view = 120
arena_size = 600
rotation_speed = 35
movement_velocity = 100

active_projectiles = []
projectile_velocity = 15
projectile_dimension = 10

enemy_list = []
enemy_dimension = 40
enemy_velocity = 0.3

def create_enemies():
    global enemy_list
    enemy_list = []
    for i in range(5):
        x_coord = random.randint(-arena_size + 100, arena_size - 100)
        y_coord = random.randint(-arena_size + 100, arena_size - 100)
        if abs(x_coord) < 150 and abs(y_coord) < 150:
            x_coord = random.choice([-1, 1]) * random.randint(200, arena_size - 100)
            y_coord = random.choice([-1, 1]) * random.randint(200, arena_size - 100)
        scale_value = 1.0
        scale_change = 0.01
        enemy_list.append([x_coord, y_coord, 0, scale_value, scale_change])

def draw_text(x_pos, y_pos, text_content, font_style=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x_pos, y_pos)
    for character in text_content:
        glutBitmapCharacter(font_style, ord(character))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_arena():
    glBegin(GL_QUADS)
    glColor3f(1, 1, 1)
    glVertex3f(-arena_size, arena_size, 0)
    glVertex3f(0, arena_size, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(-arena_size, 0, 0)

    glVertex3f(arena_size, -arena_size, 0)
    glVertex3f(0, -arena_size, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(arena_size, 0, 0)

    glColor3f(0.7, 0.5, 0.95)
    glVertex3f(-arena_size, -arena_size, 0)
    glVertex3f(-arena_size, 0, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(0, -arena_size, 0)

    glVertex3f(arena_size, arena_size, 0)
    glVertex3f(arena_size, 0, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(0, arena_size, 0)
    glEnd()

    glPushMatrix()
    glColor3f(0.5, 0.5, 0.5)

    glBegin(GL_QUADS)
    glVertex3f(-arena_size, -arena_size, 0)
    glVertex3f(arena_size, -arena_size, 0)
    glVertex3f(arena_size, -arena_size, 100)
    glVertex3f(-arena_size, -arena_size, 100)
    glEnd()

    glBegin(GL_QUADS)
    glVertex3f(-arena_size, arena_size, 0)
    glVertex3f(arena_size, arena_size, 0)
    glVertex3f(arena_size, arena_size, 100)
    glVertex3f(-arena_size, arena_size, 100)
    glEnd()

    glBegin(GL_QUADS)
    glVertex3f(-arena_size, -arena_size, 0)
    glVertex3f(-arena_size, arena_size, 0)
    glVertex3f(-arena_size, arena_size, 100)
    glVertex3f(-arena_size, -arena_size, 100)
    glEnd()

    glBegin(GL_QUADS)
    glVertex3f(arena_size, -arena_size, 0)
    glVertex3f(arena_size, arena_size, 0)
    glVertex3f(arena_size, arena_size, 100)
    glVertex3f(arena_size, -arena_size, 100)
    glEnd()

    glPopMatrix()

def draw_player():
    global player_position, player_rotation, is_game_over
    
    glPushMatrix()
    glTranslatef(player_position[0], player_position[1], player_position[2])
    glRotatef(player_rotation, 0, 0, 1)
    
    if is_game_over:
        glRotatef(90, 1, 0, 0)
    
    glColor3f(0.4, 0.6, 0.3)
    glPushMatrix()
    glTranslatef(0, 0, player_dimension/3)
    glScalef(player_dimension/3, player_dimension/4, player_dimension/2)
    glutSolidCube(1)
    glPopMatrix()
    
    glColor3f(0.8, 0.8, 0.8)
    glPushMatrix()
    glTranslatef(0, 0, player_dimension*0.75)
    gluSphere(gluNewQuadric(), player_dimension/4, 20, 20)
    glPopMatrix()
    
    glColor3f(0.3, 0.3, 0.3)
    glPushMatrix()
    glTranslatef(player_dimension/3, 0, player_dimension/3)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), player_dimension/15, player_dimension/15, player_dimension/1.5, 10, 10)
    glTranslatef(0, 0, player_dimension/1.5)
    gluCylinder(gluNewQuadric(), player_dimension/20, player_dimension/20, player_dimension/4, 8, 8)
    glPopMatrix()
    
    leg_height = player_dimension/2
    leg_radius = player_dimension/8
    
    glColor3f(0.2, 0.2, 0.5)
    glPushMatrix()
    glTranslatef(-player_dimension/6, 0, 0)
    glRotatef(90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), leg_radius, leg_radius*0.8, leg_height, 10, 10)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(player_dimension/6, 0, 0)
    glRotatef(90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), leg_radius, leg_radius*0.8, leg_height, 10, 10)
    glPopMatrix()
    
    arm_length = player_dimension/3
    arm_radius = player_dimension/12
    
    glColor3f(0.4, 0.6, 0.3)
    glPushMatrix()
    glTranslatef(0, -player_dimension/3, player_dimension/3)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), arm_radius, arm_radius, arm_length, 10, 10)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(0, player_dimension/3, player_dimension/3)
    glRotatef(-90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), arm_radius, arm_radius, arm_length, 10, 10)
    glPopMatrix()
    
    glPopMatrix()

def draw_bullets():
    global active_projectiles
    
    for projectile in active_projectiles:
        x_pos, y_pos, z_pos, angle = projectile
        glPushMatrix()
        glTranslatef(x_pos, y_pos, z_pos)
        glColor3f(1.0, 0.5, 0.0)
        glutSolidCube(projectile_dimension)
        glPopMatrix()

def draw_enemies():
    global enemy_list
    
    for enemy in enemy_list:
        x_pos, y_pos, z_pos, scale, _ = enemy
        glPushMatrix()
        glTranslatef(x_pos, y_pos, z_pos)
        glScalef(scale, scale, scale)
        
        glColor3f(1.0, 0.0, 0.0)
        glutSolidCube(enemy_dimension)
        
        glPushMatrix()
        glTranslatef(0, 0, enemy_dimension/1.5)
        glColor3f(0.8, 0.0, 0.0)
        gluSphere(gluNewQuadric(), enemy_dimension/2, 16, 16)
        glPopMatrix()
        
        glPushMatrix()
        glColor3f(0.7, 0.0, 0.0)
        
        glPushMatrix()
        glTranslatef(-enemy_dimension/1.5, 0, 0)
        glRotatef(90, 0, 1, 0)
        gluCylinder(gluNewQuadric(), enemy_dimension/6, enemy_dimension/6, enemy_dimension/2, 8, 2)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(enemy_dimension/1.5, 0, 0)
        glRotatef(-90, 0, 1, 0)
        gluCylinder(gluNewQuadric(), enemy_dimension/6, enemy_dimension/6, enemy_dimension/2, 8, 2)
        glPopMatrix()
        
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(0, enemy_dimension/3, enemy_dimension/1.2)
        
        glPushMatrix()
        glTranslatef(-enemy_dimension/5, 0, 0)
        glColor3f(1.0, 1.0, 1.0)
        gluSphere(gluNewQuadric(), enemy_dimension/8, 8, 8)
        
        glTranslatef(0, enemy_dimension/10, 0)
        glColor3f(0.0, 0.0, 0.0)
        gluSphere(gluNewQuadric(), enemy_dimension/16, 6, 6)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(enemy_dimension/5, 0, 0)
        glColor3f(1.0, 1.0, 1.0)
        gluSphere(gluNewQuadric(), enemy_dimension/8, 8, 8)
        
        glTranslatef(0, enemy_dimension/10, 0)
        glColor3f(0.0, 0.0, 0.0)
        gluSphere(gluNewQuadric(), enemy_dimension/16, 6, 6)
        glPopMatrix()
        
        glPopMatrix()
        
        glPopMatrix()

def update_bullets():
    global active_projectiles, enemy_list, player_score, missed_shots, is_cheat_active
    
    new_projectiles = []
    for projectile in active_projectiles:
        x_pos, y_pos, z_pos, angle = projectile
        
        radian_angle = math.radians(angle)
        new_x = x_pos + projectile_velocity * math.cos(radian_angle)
        new_y = y_pos + projectile_velocity * math.sin(radian_angle)
        
        if (abs(new_x) > arena_size or abs(new_y) > arena_size):
            if not is_cheat_active:
                missed_shots += 1
                print(f"Projectile missed: {missed_shots}")
            continue
        
        hit_detected = False
        for i, enemy in enumerate(enemy_list):
            enemy_x, enemy_y, enemy_z, scale, _ = enemy
            distance = math.sqrt((new_x - enemy_x)**2 + (new_y - enemy_y)**2)
            
            if distance < enemy_dimension * scale:
                hit_detected = True
                player_score += 1
                respawn_enemy(i)
                break
        
        if not hit_detected:
            new_projectiles.append([new_x, new_y, z_pos, angle])
    
    active_projectiles = new_projectiles

def update_enemies():
    global enemy_list, player_position, player_health, is_game_over
    
    if is_game_over:
        return
        
    for i, enemy in enumerate(enemy_list):
        x_pos, y_pos, z_pos, scale, scale_dir = enemy
        
        new_scale = scale + scale_dir
        if new_scale > 1.2 or new_scale < 0.8:
            scale_dir = -scale_dir
        new_scale = max(0.8, min(1.2, new_scale))
        
        dx = player_position[0] - x_pos
        dy = player_position[1] - y_pos
        distance = math.sqrt(dx*dx + dy*dy)
        
        if distance > 0:
            x_pos += (dx / distance) * enemy_velocity
            y_pos += (dy / distance) * enemy_velocity
        
        if distance < (player_dimension/2 + enemy_dimension*scale):
            player_health -= 1
            print(f"Remaining health: {player_health}")
            if player_health <= 0:
                is_game_over = True
            
            respawn_enemy(i)
        else:
            enemy_list[i] = [x_pos, y_pos, z_pos, new_scale, scale_dir]

def respawn_enemy(index):
    x_coord = random.randint(-arena_size + 100, arena_size - 100)
    y_coord = random.randint(-arena_size + 100, arena_size - 100)
    
    if abs(x_coord - player_position[0]) < 200 and abs(y_coord - player_position[1]) < 200:
        x_coord = random.choice([-1, 1]) * random.randint(300, arena_size - 100)
        y_coord = random.choice([-1, 1]) * random.randint(300, arena_size - 100)
    scale_value = 1.0
    scale_change = 0.01
    enemy_list[index] = [x_coord, y_coord, 0, scale_value, scale_change]

def shoot_bullet():
    global active_projectiles, player_position, player_rotation
    
    if is_game_over:
        return
        
    radian_angle = math.radians(player_rotation)
    projectile_x = player_position[0] + player_dimension * math.cos(radian_angle)
    projectile_y = player_position[1] + player_dimension * math.sin(radian_angle)
    projectile_z = player_position[2] + player_dimension/3

    active_projectiles.append([projectile_x, projectile_y, projectile_z, player_rotation])

def aim_enemy(enemy_index):
    global active_projectiles, player_position, player_rotation, enemy_list
    
    if is_game_over or enemy_index >= len(enemy_list):
        return
    
    enemy = enemy_list[enemy_index]
    enemy_x, enemy_y, _, _, _ = enemy
    
    dx = enemy_x - player_position[0]
    dy = enemy_y - player_position[1]
    
    target_angle = math.degrees(math.atan2(dy, dx))
    
    player_rotation = target_angle
    
    radian_angle = math.radians(target_angle)
    projectile_x = player_position[0] + player_dimension * math.cos(radian_angle)
    projectile_y = player_position[1] + player_dimension * math.sin(radian_angle)
    projectile_z = player_position[2] + player_dimension/3
    
    active_projectiles.append([projectile_x, projectile_y, projectile_z, target_angle])

def update_cheat():
    global is_cheat_active, player_rotation, cheat_counter, enemy_list
    
    if is_cheat_active and not is_game_over and enemy_list:
        cheat_counter += 1
        
        if cheat_counter >= 20:
            cheat_counter = 0
            
            closest_enemy_index = 0
            min_distance = float('inf')
            
            for i, enemy in enumerate(enemy_list):
                enemy_x, enemy_y, _, _, _ = enemy
                distance = math.sqrt((player_position[0] - enemy_x)**2 + (player_position[1] - enemy_y)**2)
                
                if distance < min_distance:
                    min_distance = distance
                    closest_enemy_index = i
            
            aim_enemy(closest_enemy_index)

def handle_keys(key, x, y):
    global player_position, player_rotation, is_cheat_active, is_auto_aim_active, is_game_over, player_health, player_score, missed_shots
    
    if is_game_over and key == b'r':
        reset_game()
        return
        
    if is_game_over:
        return
        
    if key == b'w':
        radian_angle = math.radians(player_rotation)
        new_x = player_position[0] + movement_velocity * math.cos(radian_angle)
        new_y = player_position[1] + movement_velocity * math.sin(radian_angle)
       
        if abs(new_x) < arena_size - player_dimension and abs(new_y) < arena_size - player_dimension:
            player_position[0] = new_x
            player_position[1] = new_y

    if key == b's':
        radian_angle = math.radians(player_rotation)
        new_x = player_position[0] - movement_velocity * math.cos(radian_angle)
        new_y = player_position[1] - movement_velocity * math.sin(radian_angle)
        
        if abs(new_x) < arena_size - player_dimension and abs(new_y) < arena_size - player_dimension:
            player_position[0] = new_x
            player_position[1] = new_y

    if key == b'a' and not is_cheat_active:
        player_rotation = (player_rotation + rotation_speed) % 360

    if key == b'd' and not is_cheat_active:
        player_rotation = (player_rotation - rotation_speed) % 360

    if key == b'c':
        is_cheat_active = not is_cheat_active
        cheat_counter = 0

    if key == b'v' and is_cheat_active:
        is_auto_aim_active = not is_auto_aim_active

def handle_special(key, x, y):
    global view_position, view_rotation, view_elevation
    
    if key == GLUT_KEY_UP:
        view_elevation = min(view_elevation + 20, 800)

    if key == GLUT_KEY_DOWN:
        view_elevation = max(view_elevation - 20, 100)

    if key == GLUT_KEY_LEFT:
        view_rotation = (view_rotation + 5) % 360

    if key == GLUT_KEY_RIGHT:
        view_rotation = (view_rotation - 5) % 360
        
    update_view()

def update_view():
    global view_position, view_rotation, view_elevation, view_mode, player_position, is_auto_aim_active, is_cheat_active
    
    if view_mode == "first_person":
        if is_auto_aim_active and is_cheat_active:
            radian_angle = math.radians(player_rotation)
            view_x = player_position[0] - 100 * math.cos(radian_angle)
            view_y = player_position[1] - 100 * math.sin(radian_angle)
            view_z = player_position[2] + 50
            view_position = (view_x, view_y, view_z)
        else:
            view_position = (player_position[0], player_position[1], player_position[2] + 50)
    else:
        radian_angle = math.radians(view_rotation)
        view_x = 500 * math.cos(radian_angle)
        view_y = 500 * math.sin(radian_angle)
        view_z = view_elevation
        view_position = (view_x, view_y, view_z)

def handle_mouse(button, state, x, y):
    global view_mode
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN and not is_game_over:
        shoot_bullet()
        print(f"Projectile fired")

    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        if view_mode == "third_person":
            view_mode = "first_person"
        else:
            view_mode = "third_person"
        update_view()

def setup_camera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    
    gluPerspective(field_of_view, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    x, y, z = view_position
    
    if view_mode == "first_person":
        radian_angle = math.radians(player_rotation)
        look_x = player_position[0] + 100 * math.cos(radian_angle)
        look_y = player_position[1] + 100 * math.sin(radian_angle)
        look_z = player_position[2]
        
        gluLookAt(x, y, z,
                  look_x, look_y, look_z,
                  0, 0, 1)
    else:
        gluLookAt(x, y, z,
                  0, 0, 0,
                  0, 0, 1)

def update_game():
    global is_game_over, missed_shots
    
    if not is_game_over:
        update_bullets()
        update_enemies()
        
    if missed_shots >= 10 and not is_cheat_active:
        is_game_over = True
        
    if is_cheat_active:
        update_cheat()
        
    update_view()
    
    glutPostRedisplay()

def reset_game():
    global is_game_over, player_health, player_score, missed_shots, player_position, player_rotation
    global active_projectiles, is_cheat_active, is_auto_aim_active, view_mode, view_rotation, view_elevation
    global cheat_counter
    
    is_game_over = False
    player_health = 5
    player_score = 0
    missed_shots = 0
    player_position = [0, 0, 0]
    player_rotation = 0
    active_projectiles = []
    is_cheat_active = False
    is_auto_aim_active = False
    view_mode = "third_person"
    view_rotation = 0
    view_elevation = 500
    cheat_counter = 0
    create_enemies()
    update_view()

def draw_game():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)

    setup_camera()

    draw_arena()
    draw_player()
    draw_bullets()
    draw_enemies()

    draw_text(10, 770, f"Health: {player_health}")
    draw_text(10, 740, f"Score: {player_score}")
    draw_text(10, 710, f"Missed Shots: {missed_shots}")
    
    if is_cheat_active:
        draw_text(10, 680, "CHEAT MODE: ON")
        if is_auto_aim_active:
            draw_text(10, 650, "AUTO AIM: ON")
    
    if is_game_over:
        draw_text(400, 400, "GAME OVER")
        draw_text(350, 370, "Press 'R' to restart")

    glutSwapBuffers()

def init_game():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    window = glutCreateWindow(b"Bullet Frenzy")

    glEnable(GL_DEPTH_TEST)
    
    create_enemies()
    
    glutDisplayFunc(draw_game)
    glutKeyboardFunc(handle_keys)
    glutSpecialFunc(handle_special)
    glutMouseFunc(handle_mouse)
    glutIdleFunc(update_game)

    glutMainLoop()

if __name__ == "__main__":
    init_game()