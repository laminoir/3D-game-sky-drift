# ==========================================
# SKY DRIFT: INFINITE
# 3D Flight Game built with PyOpenGL
# ==========================================

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import time
import sys

# --- GAME SETTINGS & CONSTANTS ---
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
FOV_Y = 90  
MAX_ALTITUDE = 1500
LANE_WIDTH = 150.0   
ALT_STEP = 150.0     

# --- GLOBAL GAME VARIABLES ---
quadric = None
last_frame_time = 0

# Player position and movement targets
p_x, p_y, p_z = 0.0, 0.0, 0.0  
base_target_x, base_target_z = 0.0, 0.0  
target_x, target_z = 0.0, 0.0            
p_pitch = 0.0  
p_roll = 0.0   
p_speed = 400.0 

# Score and Status
game_state = "START"  # START, PLAYING, GAMEOVER
game_mode = "NONE"    # GEM or FIGHT
score = 0
hull = 100
missiles = 5
is_day = True         

# Boss & Enemy Tracking
enemies_killed = 0
boss_spawn_threshold = 6
boss_active = False

# Cheat Toggles
first_person = False
cheat_mode = False 
cheat_invincible = False
cheat_infinite_missiles = False
boost_active = False

# Game Entities Lists & On-Screen Console Log Buffer
bullets = []
enemy_bullets = []
enemy_planes = []
clouds = []
treasures = []
mines = []
stars = []
trees = []
game_console_log = []  
furthest_spawn_y = 0.0 

def log_message(text):
    global game_console_log
    print(text)  
    game_console_log.append(text)
    if len(game_console_log) > 5:  
        game_console_log.pop(0)

# --- ENVIRONMENT SETUP ---
def setup_scenery():
    global clouds, stars, trees
    clouds.clear()
    stars.clear()
    trees.clear()
    
    for _ in range(8):
        clouds.append({
            'x': random.uniform(-2000, 2000),
            'y': p_y + random.uniform(-1000, 5000),
            'z': random.uniform(300, MAX_ALTITUDE),
            'size': random.uniform(100, 250)
        })
        
    for _ in range(300):
        stars.append({
            'x': random.uniform(-2000, 2000),
            'y': p_y + random.uniform(-1000, 5000),
            'z': random.uniform(500, MAX_ALTITUDE + 1500)
        })
        
    for _ in range(80):
        side = random.choice([-1, 1])
        trees.append({
            'x': random.uniform(600, 2000) * side,
            'y': p_y + random.uniform(-1000, 5000),
            'h': random.uniform(100, 350),
            'r': random.uniform(40, 120)
        })

def start_new_game(mode):
    global p_x, p_y, p_z, target_x, target_z, base_target_x, base_target_z, p_pitch, p_roll, p_speed
    global score, hull, missiles, game_mode, game_state, is_day
    global bullets, enemy_bullets, enemy_planes, treasures, mines, furthest_spawn_y
    global enemies_killed, boss_active, boss_spawn_threshold, game_console_log
    global cheat_mode, cheat_invincible, cheat_infinite_missiles, boost_active
    
    cheat_mode = False
    cheat_invincible = False
    cheat_infinite_missiles = False
    boost_active = False
    
    game_mode = mode
    game_state = "PLAYING"
    
    p_x, p_y, p_z = 0.0, 0.0, 0.0
    base_target_x, base_target_z = 0.0, 0.0
    target_x, target_z = 0.0, 0.0
    p_pitch, p_roll = 0.0, 0.0
    p_speed = 400.0 
    furthest_spawn_y = 2000.0
    
    score = 0
    hull = 100
    missiles = 5
    enemies_killed = 0
    boss_active = False
    boss_spawn_threshold = random.randint(6, 10)
    is_day = True
    
    bullets.clear()
    enemy_bullets.clear()
    enemy_planes.clear()
    treasures.clear()
    mines.clear()
    game_console_log.clear()
    
    log_message(f"Game started in {game_mode} mode.")
    setup_scenery()

def generate_gems():
    global furthest_spawn_y
    tx = random.choice([-LANE_WIDTH, 0, LANE_WIDTH])
    tz = random.choice([ALT_STEP, ALT_STEP*2, ALT_STEP*3])
    
    start_y = max(p_y + 2000, furthest_spawn_y + 600)
    row_length = random.randint(6, 12)
    bomb_index = random.randint(2, row_length - 3) if random.random() > 0.5 else -1
    
    for i in range(row_length):
        obj_y = start_y + (i * 150) 
        if i == bomb_index:
            mines.append({'x': tx, 'y': obj_y, 'z': tz, 'spin': 0})
        else:
            treasures.append({'x': tx, 'y': obj_y, 'z': tz, 'spin': 0})
        furthest_spawn_y = obj_y

# --- GRAPHICS & RENDERING ---
def render_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18, r=1, g=1, b=1):
    glColor3f(r, g, b)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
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

def draw_infinite_terrain():
    glBegin(GL_QUADS)
    if is_day:
        glColor3f(0.1, 0.4, 0.1) 
    else:
        glColor3f(0.05, 0.10, 0.05) 
    glVertex3f(-2000, p_y + 4000, 0)
    glVertex3f(2000, p_y + 4000, 0)
    glVertex3f(2000, p_y - 2000, 0)
    glVertex3f(-2000, p_y - 2000, 0)
    glEnd()

def draw_world_environment():
    if not is_day:
        glColor3f(1.0, 1.0, 1.0)
        glPointSize(2)
        glBegin(GL_POINTS)
        for s in stars:
            glVertex3f(s['x'], s['y'], s['z'])
        glEnd()

    if is_day:
        glColor3f(0.9, 0.9, 0.9)
    else:
        glColor3f(0.2, 0.2, 0.25)
    for c in clouds:
        glPushMatrix()
        glTranslatef(c['x'], c['y'], c['z'])
        gluSphere(quadric, c['size'], 10, 10)
        glPopMatrix()

    for t in trees:
        glPushMatrix()
        glTranslatef(t['x'], t['y'], 0)
        glColor3f(0.4, 0.2, 0.0) 
        gluCylinder(quadric, t['r']*0.2, t['r']*0.2, t['h']*0.6, 10, 10)
        glTranslatef(0, 0, t['h']*0.6)
        if is_day:
            glColor3f(0.1, 0.5, 0.1)
        else:
            glColor3f(0.05, 0.25, 0.05)
        gluSphere(quadric, t['r'], 10, 10)
        glPopMatrix()

def draw_jet_plane(is_player=True):
    glPushMatrix()
    if not is_player: 
        glScalef(1.5, 1.5, 1.5)
        glColor3f(0.8, 0.0, 0.8) 
    else: 
        glColor3f(0.8, 0.8, 0.8) 
        
    glPushMatrix()
    glTranslatef(-15, 0, 0) 
    glRotatef(90, 0, 1, 0) 
    gluCylinder(quadric, 4, 4, 30, 10, 10) 
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(15, 0, 0)
    glColor3f(0.3, 0.3, 0.3)
    gluSphere(quadric, 4, 10, 10) 
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(0, 0, 0)
    glColor3f(0.5, 0.5, 0.5)
    glScalef(4.0, 20.0, 0.5) 
    glutSolidCube(1) 
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(-12, 0, 5)
    glScalef(4.0, 0.5, 8.0) 
    glutSolidCube(1) 
    glPopMatrix()
    
    if is_player:
        glPushMatrix()
        glTranslatef(-18, 0, 0)
        glRotatef(-90, 0, 1, 0)
        glColor3f(1.0, 0.5, 0.0) 
        flicker = random.uniform(0.9, 1.1)
        if boost_active:
            flicker *= 1.5
        gluCylinder(quadric, 3, 0, 15 * flicker, 10, 10)
        glPopMatrix()

    glPopMatrix()

def draw_boss_giant(e):
    t = time.time()
    
    gem_x = e.get('gem_offset_x', 0)
    gem_y = e.get('gem_offset_y', -500)
    gem_z = e.get('gem_offset_z', 450)
    
    glPushMatrix()
    glTranslatef(gem_x, gem_y, gem_z)
    glRotatef(t * 100, 1, 1, 1) 
    glColor3f(0.0, 1.0, 1.0) 
    glScalef(250, 250, 250) 
    glutSolidCube(1)
    glColor3f(1.0, 0.0, 1.0) 
    gluSphere(quadric, 0.6, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, 0, 700) 
    glScalef(1200, 200, 800) 
    glColor3f(1.0, 1.0, 0.0) 
    glutSolidCube(1)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(0, 0, 1300)
    glColor3f(1.0, 0.7, 0.0) 
    gluSphere(quadric, 200, 20, 20)
    
    for ex in [-70, 70]:
        glPushMatrix()
        glTranslatef(ex, -180, 50)
        glColor3f(1.0, 1.0, 1.0)
        gluSphere(quadric, 35, 10, 10)
        glPopMatrix()
        
    glPushMatrix()
    glTranslatef(0, -190, -50)
    glColor3f(1.0, 0.0, 1.0)
    glScalef(100, 20, 30)
    glutSolidCube(1)
    glPopMatrix()
    glPopMatrix()
    
    glColor3f(1.0, 0.4, 0.8) 
    for lx in [-400, 400]:
        glPushMatrix()
        glTranslatef(lx, 0, 0)
        gluCylinder(quadric, 100, 100, 400, 15, 15)
        glPopMatrix()
        
    left_arm_angle = e.get('left_arm_offset', 0)
    right_arm_angle = e.get('right_arm_offset', 0)
    
    for ax, angle in [(-700, left_arm_angle), (700, right_arm_angle)]:
        glPushMatrix()
        glTranslatef(ax, 0, 1000) 
        glRotatef(angle, 1, 0, 0)
        glRotatef(angle * 0.5, 0, 1, 0)
        glRotatef(180, 1, 0, 0) 
        glColor3f(1.0, 0.4, 0.8) 
        gluCylinder(quadric, 80, 80, 700, 15, 15)
        glPopMatrix()

def draw_entities():
    glPushMatrix()
    glTranslatef(p_x, p_y, p_z)
    glRotatef(90, 0, 0, 1)       
    glRotatef(-p_pitch, 0, 1, 0) 
    glRotatef(p_roll, 1, 0, 0)   
    draw_jet_plane(is_player=True)
    glPopMatrix()
    
    for e in enemy_planes:
        glPushMatrix()
        glTranslatef(e['x'], e['y'], e['z'])
        if e.get('is_boss', False):
            draw_boss_giant(e)
        else:
            glRotatef(e['yaw'], 0, 0, 1)
            glRotatef(-e['pitch'], 0, 1, 0)
            draw_jet_plane(is_player=False)
        glPopMatrix()
        
    for b in bullets:
        glPushMatrix()
        glTranslatef(b['x'], b['y'], b['z'])
        if b['is_missile']:
            glColor3f(1.0, 0.8, 0.0) 
            gluSphere(quadric, 4, 10, 10)
        else:
            glColor3f(1.0, 1.0, 0.0) 
            glutSolidCube(3)
        glPopMatrix()
        
    for eb in enemy_bullets:
        glPushMatrix()
        glTranslatef(eb['x'], eb['y'], eb['z'])
        if eb.get('is_fireball', False):
            glColor3f(1.0, 0.5, 0.0) 
            gluSphere(quadric, 35, 15, 15)
        else:
            glColor3f(1.0, 0.0, 1.0) 
            gluSphere(quadric, 6, 10, 10)
        glPopMatrix()

    for t in treasures:
        glPushMatrix()
        glTranslatef(t['x'], t['y'], t['z'])
        glRotatef(t['spin'], 0, 0, 1) 
        glRotatef(45, 1, 1, 0)
        glColor3f(0.5, 0.8, 1.0) 
        glutSolidCube(15) 
        glPopMatrix()

    for m in mines:
        glPushMatrix()
        glTranslatef(m['x'], m['y'], m['z'])
        glRotatef(m['spin'], 1, 1, 1) 
        glColor3f(0.5, 0.5, 0.5) 
        glutSolidCube(15) 
        glColor3f(1.0, 0.5, 0.0) 
        glRotatef(45, 1, 0, 0)
        glutSolidCube(18) 
        glPopMatrix()

# --- INPUT HANDLING ---
def keyboardListener(key, x, y):
    global first_person, cheat_invincible, cheat_infinite_missiles, cheat_mode, is_day, boost_active
    
    try:
        if isinstance(key, bytes):
            key = key.decode('utf-8', errors='ignore').lower()
        else:
            key = chr(key).lower()
    except Exception:
        key = ''

    if key == 'g': start_new_game("GEM")
    elif key == 'f': start_new_game("FIGHT")
    elif key == 'd': is_day = True
    elif key == 'n': is_day = False
    elif key == 'v': first_person = not first_person
    elif key == 'c': cheat_mode = not cheat_mode
    elif key == 'i': cheat_invincible = not cheat_invincible
    elif key == 'm': cheat_infinite_missiles = not cheat_infinite_missiles
    elif key == 'b': boost_active = not boost_active
    elif key == 'q' or key == '\x1b':  
        log_message("Exiting game...")
        try:
            glutLeaveMainLoop()
        except Exception:
            pass
        sys.exit(0)

def specialKeyListener(key, x, y):
    global base_target_x, base_target_z
    if game_state == "PLAYING":
        if key == GLUT_KEY_UP: base_target_z = min(base_target_z + ALT_STEP, 900.0) 
        elif key == GLUT_KEY_DOWN: base_target_z = max(0.0, base_target_z - ALT_STEP)
        elif key == GLUT_KEY_LEFT: base_target_x -= LANE_WIDTH
        elif key == GLUT_KEY_RIGHT: base_target_x += LANE_WIDTH

def mouseListener(button, state, x, y):
    global missiles
    if game_state != "PLAYING" or state != GLUT_DOWN: return
    if game_mode == "GEM": return
    
    if button == GLUT_LEFT_BUTTON:
        bullets.append({'x': p_x, 'y': p_y + 35, 'z': p_z, 'is_missile': False, 'life': 2.0})
    elif button == GLUT_RIGHT_BUTTON:
        if missiles > 0 or cheat_infinite_missiles:
            if not cheat_infinite_missiles: missiles -= 1
            bullets.append({'x': p_x, 'y': p_y + 35, 'z': p_z - 10, 'is_missile': True, 'life': 3.0})

# --- GAME LOOP & LOGIC ---
def setupCamera():
    glMatrixMode(GL_PROJECTION) 
    glLoadIdentity() 
    gluPerspective(FOV_Y, 1.25, 0.1, 8000) 
    glMatrixMode(GL_MODELVIEW) 
    glLoadIdentity() 
    if first_person:
        gluLookAt(p_x, p_y + 35, p_z, p_x, p_y + 200, p_z, 0, 0, 1) 
    else:
        gluLookAt(p_x, p_y - 80, p_z + 30, p_x, p_y, p_z, 0, 0, 1) 

def idle():
    global last_frame_time, p_x, p_y, p_z, p_roll, p_pitch, p_speed
    global score, game_state, target_z, target_x, base_target_x, base_target_z, furthest_spawn_y
    global enemies_killed, boss_active, missiles, boss_spawn_threshold
    
    current_time = time.time()
    if last_frame_time == 0: last_frame_time = current_time
    dt = current_time - last_frame_time
    last_frame_time = current_time

    for c in clouds:
        if c['y'] < p_y - 500: c['y'] += 5000
    for s in stars:
        if s['y'] < p_y - 500: s['y'] += 5000
    for t in trees:
        if t['y'] < p_y - 500: 
            t['y'] += 6000
            t['x'] = random.uniform(600, 2000) * random.choice([-1, 1])

    if game_state == "GAMEOVER":
        if p_z > 5:
            p_z -= 200 * dt   
            p_pitch = -20   
            p_y += (p_speed * 0.5) * dt  
        else:
            p_z = 0; p_pitch = 0
        glutPostRedisplay() 
        return

    is_flying = p_z > 50
    if is_flying and game_state == "PLAYING":
        base_speed = min(1200.0, p_speed + (10.0 * dt))
        p_speed = base_speed * (2.0 if boost_active else 1.0)

    # --- SEPARATE CHEAT MODES FOR GEM VS FIGHT ---
    if cheat_mode and is_flying:
        if game_mode == "GEM":
            # Sort all upcoming items by distance (y-axis)
            all_items = sorted(treasures + mines, key=lambda i: i['y'])
            upcoming = [i for i in all_items if i['y'] > p_y]
            
            if len(upcoming) > 0:
                target_item = upcoming[0]
                
                # Check if the immediate next upcoming item is a killing mine/bomb
                if target_item in mines and 0 < (target_item['y'] - p_y) < 600:
                    # Look for the last normal gem consumed just before this mine
                    prev_gems = [g for g in upcoming if g in treasures and g['y'] < target_item['y']]
                    if prev_gems:
                        last_gem = prev_gems[-1]
                        # Target the last gem first
                        base_target_x = last_gem['x']
                        base_target_z = last_gem['z']
                        
                        # When getting close to the killing mine, automatically shift right to evade, then snap back to the next gem after it
                        if (target_item['y'] - p_y) < 300:
                            base_target_x = min(target_item['x'] + LANE_WIDTH, LANE_WIDTH * 2)
                            base_target_z = target_item['z']
                    else:
                        base_target_x = min(target_item['x'] + LANE_WIDTH, LANE_WIDTH * 2)
                        base_target_z = target_item['z']
                else:
                    # Normal auto-collection tracking for standard gems
                    base_target_x = target_item['x']
                    base_target_z = target_item['z']

        elif game_mode == "FIGHT":
            # FIGHT CHEAT MODE: Original auto-dodge logic keeping shooting fully authorized
            in_danger = False
            for threat in enemy_bullets + enemy_planes:
                if threat.get('is_boss', False): continue 
                dy = threat['y'] - p_y
                if 0 < dy < 1200:
                    danger_rad = 110 if threat.get('is_fireball', False) else 90
                    if abs(threat['x'] - base_target_x) < danger_rad and abs(threat['z'] - base_target_z) < danger_rad:
                        in_danger = True
                        break
                        
            if in_danger:
                possible_shifts = [base_target_x - LANE_WIDTH, base_target_x + LANE_WIDTH]
                valid_shifts = [x for x in possible_shifts if -LANE_WIDTH * 2 <= x <= LANE_WIDTH * 2]
                if valid_shifts:
                    base_target_x = random.choice(valid_shifts)

    target_x = base_target_x
    target_z = base_target_z

    p_y += p_speed * dt
    p_x += (target_x - p_x) * 10 * dt  
    p_z += (target_z - p_z) * 10 * dt  
    
    if target_x < p_x - 5: p_roll = -30
    elif target_x > p_x + 5: p_roll = 30
    else: p_roll *= 0.8
    if target_z > p_z + 5: p_pitch = 15
    elif target_z < p_z - 5: p_pitch = -15
    else: p_pitch *= 0.8

    # --- GEM COLLECTION MODE LOGIC (NO ENEMIES) ---
    if game_mode == "GEM" and is_flying:
        if p_y > furthest_spawn_y - 2000: generate_gems()

        for t in treasures[:]:
            t['spin'] = (t['spin'] + 90 * dt) % 360
            if math.sqrt((p_x - t['x'])**2 + (p_y - t['y'])**2 + (p_z - t['z'])**2) < 40:
                pts = 2 if boost_active else 1
                score += pts
                log_message(f"Gem Collected! (+{pts}) Score: {score}")
                treasures.remove(t)
            elif t['y'] < p_y - 200: treasures.remove(t)
                
        for m in mines[:]:
            m['spin'] = (m['spin'] + 45 * dt) % 360
            if math.sqrt((p_x - m['x'])**2 + (p_y - m['y'])**2 + (p_z - m['z'])**2) < 35:
                if not cheat_invincible: game_state = "GAMEOVER"
            elif m['y'] < p_y - 200: mines.remove(m)

    # --- AERIAL FIGHT MODE LOGIC ---
    if game_mode == "FIGHT" and is_flying:
        if not boss_active:
            if enemies_killed < boss_spawn_threshold and len(enemy_planes) < 4: 
                if random.random() < 0.08:
                    ex = random.uniform(-1800, 1800) 
                    ez = random.uniform(50, 1300)   
                    rand_y = p_y + random.uniform(4000, 8000)
                    enemy_planes.append({'x': ex, 'y': rand_y, 'z': ez, 'yaw': -90, 'pitch': 0, 'is_boss': False, 'locked_on': False})
            elif enemies_killed >= boss_spawn_threshold and len(enemy_planes) == 0:
                log_message("Warning: Giant Boss has appeared!")
                enemy_planes.append({
                    'x': 0, 'y': p_y + 8000, 'z': 0,
                    'is_boss': True, 
                    'gem_hp': 100, 
                    'gem_offset_x': 0.0, 
                    'gem_offset_y': -600.0,
                    'gem_offset_z': 650.0,
                    'last_gem_move': current_time,
                    'target_gem_offset_x': 0.0,
                    'target_gem_offset_y': -600.0,
                    'target_gem_offset_z': 650.0,
                    'last_fire': current_time,
                    'fire_delay': random.uniform(0.4, 1.0), 
                    'left_arm_offset': 0.0,
                    'right_arm_offset': 0.0,
                    'last_arm_move': current_time
                })
                boss_active = True

        for e in enemy_planes[:]:
            e_speed = 80 if e['is_boss'] else 450 
            e['y'] -= e_speed * dt
            
            if not e['is_boss']:
                if cheat_mode:
                    if not e.get('locked_on', False):
                        e['target_x'] = p_x
                        e['target_z'] = p_z
                        e['locked_on'] = True

                    tx, ty, tz = e['target_x'] - e['x'], p_y - e['y'], e['target_z'] - e['z']
                    dist = math.sqrt(tx**2 + ty**2 + tz**2)
                    if dist > 10:
                        e['yaw'] = math.degrees(math.atan2(ty, tx))
                        e['pitch'] = math.degrees(math.atan2(tz, math.hypot(tx, ty)))
                        e['x'] += (tx / dist) * e_speed * 3.0 * dt
                        e['z'] += (tz / dist) * e_speed * 3.0 * dt
                    else:
                        e['y'] -= e_speed * 2.0 * dt
                else:
                    tx, ty, tz = p_x - e['x'], p_y - e['y'], p_z - e['z']
                    dist = math.sqrt(tx**2 + ty**2 + tz**2)
                    if dist > 0:
                        e['yaw'] = math.degrees(math.atan2(ty, tx))
                        e['pitch'] = math.degrees(math.atan2(tz, math.hypot(tx, ty)))
                        e['x'] += (tx / dist) * e_speed * 3.0 * dt
                        e['z'] += (tz / dist) * e_speed * 3.0 * dt
                
                dist_to_p = math.sqrt((p_x-e['x'])**2 + (p_y-e['y'])**2 + (p_z-e['z'])**2)
                if dist_to_p < 40:
                    if not cheat_invincible: game_state = "GAMEOVER"
            
            if e['is_boss']:
                if current_time - e.get('last_arm_move', 0) > 0.8:
                    e['left_arm_offset'] = random.uniform(-80, 80)
                    e['right_arm_offset'] = random.uniform(-80, 80)
                    e['last_arm_move'] = current_time

                if current_time - e.get('last_gem_move', 0) > 3.0:
                    e['target_gem_offset_x'] = random.uniform(-250, 250)
                    e['target_gem_offset_y'] = -600 + random.uniform(-40, 40)
                    e['target_gem_offset_z'] = 650 + random.uniform(-100, 100)
                    e['last_gem_move'] = current_time

                e['gem_offset_x'] += (e['target_gem_offset_x'] - e['gem_offset_x']) * 1.5 * dt
                e['gem_offset_y'] += (e['target_gem_offset_y'] - e['gem_offset_y']) * 1.5 * dt
                e['gem_offset_z'] += (e['target_gem_offset_z'] - e['gem_offset_z']) * 1.5 * dt

                if current_time - e['last_fire'] > e.get('fire_delay', 0.8):
                    sources = [
                        (e['x'] + random.uniform(-100, 100), e['y'] - 190, e['z'] + 1250), 
                        (e['x'] - 700 + e.get('left_arm_offset', 0)*2, e['y'] - 300, e['z'] + 400), 
                        (e['x'] + 700 + e.get('right_arm_offset', 0)*2, e['y'] - 300, e['z'] + 400)  
                    ]
                    source = random.choice(sources)
                    dx, dy, dz = p_x - source[0], p_y - source[1], p_z - source[2]
                    dist_3d = math.sqrt(dx**2 + dy**2 + dz**2)
                    if dist_3d > 0:
                        enemy_bullets.append({
                            'x': source[0], 'y': source[1], 'z': source[2],
                            'dx': dx/dist_3d, 'dy': dy/dist_3d, 'dz': dz/dist_3d,
                            'is_fireball': True
                        })
                    e['last_fire'] = current_time
                    e['fire_delay'] = random.uniform(0.4, 1.0)

                if abs(p_y - e['y']) < 200: 
                    if not cheat_invincible: game_state = "GAMEOVER"
                    
            if e['y'] < p_y - 2000:
                enemy_planes.remove(e)

        for eb in enemy_bullets[:]:
            b_speed = 900 if eb.get('is_fireball', False) else 1200
            eb['x'] += eb['dx'] * b_speed * dt
            eb['y'] += eb['dy'] * b_speed * dt
            eb['z'] += eb['dz'] * b_speed * dt
            hit_rad = 35 if eb.get('is_fireball', False) else 30
            if math.sqrt((p_x-eb['x'])**2 + (p_y-eb['y'])**2 + (p_z-eb['z'])**2) < hit_rad:
                if not cheat_invincible: game_state = "GAMEOVER"
                enemy_bullets.remove(eb)
            elif eb['y'] < p_y - 500: enemy_bullets.remove(eb)

    for b in bullets[:]:
        b['life'] -= dt
        if b['life'] <= 0:
            bullets.remove(b)
            continue
            
        b['y'] += 1500 * dt 
            
        hit = False
        for e in enemy_planes:
            if e.get('is_boss'):
                gem_x = e['x'] + e.get('gem_offset_x', 0)
                gem_y = e['y'] + e.get('gem_offset_y', 0)
                gem_z = e['z'] + e.get('gem_offset_z', 0)
                if math.sqrt((b['x']-gem_x)**2 + (b['y']-gem_y)**2 + (b['z']-gem_z)**2) < 300:
                    hit = True
            else:
                if math.sqrt((b['x']-e['x'])**2 + (b['y']-e['y'])**2 + (b['z']-e['z'])**2) < 40:
                    hit = True

            if hit:
                if e.get('is_boss'):
                    dmg = 20 if b['is_missile'] else 10
                    e['gem_hp'] -= dmg
                    log_message(f"Gem Hit! Remaining HP: {max(0, e['gem_hp'])}")
                    
                    if e['gem_hp'] <= 0:
                        pts = 1000 if boost_active else 500
                        score += pts
                        log_message("Giant Defeated! Missiles refilled to 5.")
                        missiles = 5 
                        enemies_killed = 0
                        boss_active = False
                        boss_spawn_threshold = random.randint(6, 10)
                        enemy_planes.remove(e)
                else:
                    pts = 20 if boost_active else 10
                    score += pts
                    enemies_killed += 1
                    log_message(f"Enemy Destroyed! Score: {score}")
                    enemy_planes.remove(e)
                break
        if hit: bullets.remove(b)
        
    glutPostRedisplay() 

# --- DISPLAY SCREEN CALLBACK ---
def showScreen():
    if is_day:
        sky_r = max(0.0, 0.4 - (p_z / MAX_ALTITUDE))
        sky_g = max(0.0, 0.6 - (p_z / MAX_ALTITUDE))
        sky_b = max(0.2, 0.9 - (p_z / MAX_ALTITUDE) * 0.5)
        glClearColor(sky_r, sky_g, sky_b, 1.0)
    else:
        glClearColor(0.0, 0.0, 0.05, 1.0) 
    
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT) 
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT) 

    setupCamera()
    draw_infinite_terrain()
    draw_world_environment()
    draw_entities()

    log_y = 200
    for msg in game_console_log:
        render_text(10, log_y, msg, GLUT_BITMAP_HELVETICA_12, 0.8, 1.0, 0.8)
        log_y -= 18

    if game_mode == "GEM":
        render_text(400, 750, "GEM COLLECTION MODE", GLUT_BITMAP_TIMES_ROMAN_24)
        if p_z < 50: render_text(400, 700, "Press UP Arrow to Take Off!")
    elif game_mode == "FIGHT":
        render_text(400, 750, "AERIAL FIGHT MODE", GLUT_BITMAP_TIMES_ROMAN_24)
        if boss_active:
            color = (1, 0, 1) if int(time.time() * 4) % 2 == 0 else (1, 1, 0) 
            render_text(250, 720, "WARNING: GIANT BOSS APPROACHING!", GLUT_BITMAP_HELVETICA_18, *color)
        if p_z < 50: render_text(400, 690, "Press UP Arrow to Take Off!")

    render_text(10, 770, f"Score: {score}")
    render_text(10, 740, f"Speed: {int(p_speed)} | Altitude: {int(p_z)}")
    render_text(10, 710, f"Environment: {'DAY' if is_day else 'NIGHT'} (Press D / N)")
    if game_mode == "FIGHT":
        render_text(10, 680, f"Missiles: {missiles} (Right-Click)")
    
    if cheat_mode: render_text(10, 130, "CHEAT MODE ACTIVE (C)", GLUT_BITMAP_HELVETICA_12)
    if boost_active: render_text(10, 115, "AFTERBURNER BOOST ACTIVE (B)", GLUT_BITMAP_HELVETICA_12, 1, 0.5, 0)
    if cheat_invincible: render_text(10, 100, "INVINCIBILITY ACTIVE (I)", GLUT_BITMAP_HELVETICA_12)

    if game_state == "START":
        render_text(350, 450, "SKY DRIFT: INFINITE", GLUT_BITMAP_TIMES_ROMAN_24)
        render_text(370, 400, "Press 'G' for Gem Mode")
        render_text(370, 360, "Press 'F' for Fight Mode")
        render_text(370, 320, "Press 'Q' or ESC to Exit")
    elif game_state == "GAMEOVER":
        render_text(380, 450, "CRASH LANDING!", GLUT_BITMAP_TIMES_ROMAN_24)
        render_text(360, 400, "Press 'G' to restart Gem Mode")
        render_text(360, 360, "Press 'F' to restart Fight Mode")
        render_text(360, 320, "Press 'Q' or ESC to Exit")

    glutSwapBuffers() 

# --- PROGRAM ENTRY POINT ---
def main():
    global quadric
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH) 
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT) 
    glutInitWindowPosition(100, 100) 
    glutCreateWindow(b"SkyDrift: Infinite") 
    
    glEnable(GL_DEPTH_TEST) 
    quadric = gluNewQuadric() 
    
    glutDisplayFunc(showScreen) 
    glutKeyboardFunc(keyboardListener) 
    glutSpecialFunc(specialKeyListener) 
    glutMouseFunc(mouseListener) 
    glutIdleFunc(idle) 
    
    glutMainLoop() 

main()