import pygame
import sys
import random

# =========================
# INIT
# =========================
pygame.init()
pygame.mixer.init()

pygame.mixer.music.load("asset ular/SoundInGame.wav")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

width, height = 600, 400
cell_size = 20
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Snake Game Deluxe")

BLACK = (0, 0, 0)
clock = pygame.time.Clock()
fullscreen = False

def toggle_fullscreen():
    global screen, fullscreen

    fullscreen = not fullscreen

    if fullscreen:
        screen = pygame.display.set_mode((width, height), pygame.FULLSCREEN)
    else:
        screen = pygame.display.set_mode((width, height))

# =========================
# STAR BACKGROUND 
# =========================
stars = []
for _ in range(80):
    stars.append([
        random.randint(0, width),
        random.randint(0, height),
        random.uniform(0.5, 2.5),
        random.randint(1, 3)
    ])

def draw_stars():
    for s in stars:
        s[1] += s[2]
        if s[1] > height:
            s[0] = random.randint(0, width)
            s[1] = 0
        pygame.draw.circle(screen, (255,255,255), (int(s[0]), int(s[1])), s[3])

# =========================
# LOAD IMAGE
# =========================
def load_img(name):
    try:
        img = pygame.image.load(name).convert_alpha()
        return pygame.transform.scale(img, (cell_size, cell_size))
    except:
        s = pygame.Surface((cell_size, cell_size))
        s.fill((0,255,0))
        return s

home_bg = pygame.transform.scale(pygame.image.load("asset ular/home.png"), (width, height))

h_normal = load_img("asset ular/ular1.png")
h_open   = load_img("asset ular/ular3.png")

b_hor = load_img("asset ular/ular5.png")
b_ver = load_img("asset ular/ular6.png")

c_rb = load_img("asset ular/ular7.png")
c_lb = load_img("asset ular/ular8.png")
c_rt = load_img("asset ular/ular9.png")
c_lt = load_img("asset ular/ular10.png")

t_ver = load_img("asset ular/ular13.png")
t_hor = load_img("asset ular/ular14.png")

food_img = load_img("asset ular/apel.png")
bomb_img = pygame.transform.scale(
    pygame.image.load("asset ular/bomb.png").convert_alpha(),
    (40, 40)
)
ledakan_img = pygame.transform.scale(load_img("asset ular/efekLedakan.png"), (60,60))

eat_sound = pygame.mixer.Sound("asset ular/soundeat.wav")
gameover_sound = pygame.mixer.Sound("asset ular/songDie.wav")
loading_sound = pygame.mixer.Sound("asset ular/songLoading.wav")

# =========================
# SNAKE CLASS
# =========================
class Snake:
    def __init__(self):
        self.x = 100
        self.y = 60
        self.body = [[100,60],[80,60],[60,60]]
        self.direction = "RIGHT"
        self.change_to = "RIGHT"

    def move(self):
        if self.change_to == "UP" and self.direction != "DOWN":
            self.direction = "UP"
        if self.change_to == "DOWN" and self.direction != "UP":
            self.direction = "DOWN"
        if self.change_to == "LEFT" and self.direction != "RIGHT":
            self.direction = "LEFT"
        if self.change_to == "RIGHT" and self.direction != "LEFT":
            self.direction = "RIGHT"

        if self.direction == "UP":
            self.y -= cell_size
        if self.direction == "DOWN":
            self.y += cell_size
        if self.direction == "LEFT":
            self.x -= cell_size
        if self.direction == "RIGHT":
            self.x += cell_size

        self.x %= width
        self.y %= height

        self.body.insert(0, [self.x, self.y])

    def head(self):
        return self.body[0]

snake = Snake()

# =========================
# DATA
# =========================
def get_random():
    return [
        random.randrange(0,width//cell_size)*cell_size,
        random.randrange(0,height//cell_size)*cell_size
    ]

last_tick_sound = 0
food_list = [get_random(), get_random()]
bomb_list = [get_random(), get_random()]
bomb_visible = True
bomb_timer = pygame.time.get_ticks()
bomb_delay = 5000
exploding = False
explosion_time = 0

in_menu = True
loading = False
game_over = False
music_paused = False
gameover_start_time = 0

countdown = 1
last_count = 0
played_gameover_sound = False

# =========================
# RESET
# =========================
def reset_game():
    global snake, food_list, bomb_list
    global exploding, played_gameover_sound
    global music_paused


    music_paused = False
    pygame.mixer.music.play(-1)
    snake = Snake()
    food_list = [get_random(), get_random()]
    bomb_list = [get_random(), get_random()]
    exploding = False
    played_gameover_sound = False

# =========================
# DRAW SNAKE 
# =========================
def draw_snake(body, direction, food):
    for i, pos in enumerate(body):

        # HEAD
        if i == 0:
            img = h_open if abs(pos[0]-food[0])+abs(pos[1]-food[1]) < 60 else h_normal

            if direction == "UP":
                img = img
            elif direction == "DOWN":
                img = pygame.transform.rotate(img, 180)
            elif direction == "LEFT":
                img = pygame.transform.rotate(img, 90)
            else:
                img = pygame.transform.rotate(img, 270)

            screen.blit(img, pos)

        # TAIL 
        elif i == len(body) - 1:
            prev = body[i-1]

            if prev[0] == pos[0]:
                img = t_ver if prev[1] < pos[1] else pygame.transform.rotate(t_ver, 180)
            else:
                img = t_hor if prev[0] < pos[0] else pygame.transform.rotate(t_hor, 180)

            screen.blit(img, pos)

        # BODY 
        else:
            prev = body[i-1]
            nxt = body[i+1]

            # lurus vertical
            if prev[0] == nxt[0]:
                screen.blit(b_ver, pos)

            # lurus horizontal
            elif prev[1] == nxt[1]:
                screen.blit(b_hor, pos)

            # belokan 
            else:
                if (prev[0] < pos[0] and nxt[1] < pos[1]) or (nxt[0] < pos[0] and prev[1] < pos[1]):
                    screen.blit(c_lt, pos)
                elif (prev[0] > pos[0] and nxt[1] < pos[1]) or (nxt[0] > pos[0] and prev[1] < pos[1]):
                    screen.blit(c_rt, pos)
                elif (prev[0] < pos[0] and nxt[1] > pos[1]) or (nxt[0] < pos[0] and prev[1] > pos[1]):
                    screen.blit(c_lb, pos)
                else:
                    screen.blit(c_rb, pos)

# =========================
# MAIN LOOP
# =========================
while True:
    current = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_f:
                toggle_fullscreen()
                
            if in_menu:
                if event.key == pygame.K_SPACE:
                    in_menu = False
                    loading = True
                    countdown = 1
                    last_count = current
                    last_tick_sound = current
                    loading_sound.play()

            elif game_over:
                if event.key == pygame.K_r:
                    reset_game()
                    game_over = False
                    loading = True
                    countdown = 1
                    last_count = current
                    last_tick_sound = current
                    loading_sound.play()

                if event.key == pygame.K_h:
                    in_menu = True
                    game_over = False
                    loading = False

                    # 🔊 START MUSIC HOME / GAME LAGI
                    pygame.mixer.music.stop()
                    pygame.mixer.music.play(-1)

            else:
                if event.key == pygame.K_UP: snake.change_to="UP"
                if event.key == pygame.K_DOWN: snake.change_to="DOWN"
                if event.key == pygame.K_LEFT: snake.change_to="LEFT"
                if event.key == pygame.K_RIGHT: snake.change_to="RIGHT"
                
        if game_over and music_paused:
            if pygame.time.get_ticks() - gameover_start_time >= 4000:
                pygame.mixer.music.play(-1)
                music_paused = False

    # =========================
    # GAME LOGIC
    # =========================
    if not game_over and not in_menu and not loading:
        snake.move()
        current = pygame.time.get_ticks()

        # =========================
        # BOMB TIMER SYSTEM
        # =========================
        if bomb_visible:
            if current - bomb_timer > 5000:
                bomb_visible = False
                bomb_timer = current
        else:
            if current - bomb_timer > 5000:
                bomb_visible = True
                bomb_timer = current

        # =========================
        # FOOD CHECK 
        # =========================
        ate = False
        head = snake.head()

        for i, f in enumerate(food_list):
            if head == f:
                eat_sound.play()
                food_list[i] = get_random()
                ate = True
                break

        if not ate:
            snake.body.pop()

        # =========================
        # BOMB COLLISION 
        # =========================
        for bx, by in bomb_list:
            if abs(head[0] - bx) <= cell_size and abs(head[1] - by) <= cell_size:
                game_over = True
                exploding = True
                explosion_time = current

                pygame.mixer.music.stop()
                gameover_sound.play()
                music_paused = True
                gameover_start_time = current
                break

        # =========================
        # SELF COLLISION
        # =========================
        for b in snake.body[1:]:
            if head == b:
                game_over = True
                exploding = True
                explosion_time = current
    # =========================
    # RENDER
    # =========================
    if in_menu:
        screen.blit(home_bg,(0,0))

    elif loading:
        screen.fill((0, 0, 0))  # tetap base

        
        draw_stars()
        draw_snake(snake.body, snake.direction, food_list[0])

        for f in food_list:
            screen.blit(food_img, f)

        if bomb_visible:
            for bomb in bomb_list:
                screen.blit(bomb_img, bomb)

        overlay = pygame.Surface((width, height))
        overlay.set_alpha(120)  
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        font = pygame.font.SysFont(None, 100)
        text = font.render(str(countdown), True, (255, 255, 255))
        screen.blit(text, (width//2 - 20, height//2))

        if current - last_count > 1000:
            countdown += 1
            last_count = current

            loading_sound.play()

        if countdown>3:
            loading=False

    else:
        screen.fill(BLACK)

        draw_stars() 

        draw_snake(snake.body,snake.direction,food_list[0])
        for f in food_list:
            screen.blit(food_img, f)
        if bomb_visible:
            for bomb in bomb_list:
                screen.blit(bomb_img, bomb)

    # =========================
    # EXPLOSION
    # =========================
    if exploding:
        ox=random.randint(-5,5)
        oy=random.randint(-5,5)
        head = snake.head()
        screen.blit(ledakan_img, (head[0] + ox, head[1] + oy))
        if current-explosion_time>500:
            exploding=False

    # =========================
    # GAME OVER
    # =========================
    if game_over:
        if not played_gameover_sound:
            gameover_sound.play()
            played_gameover_sound=True

        font=pygame.font.SysFont(None,60)
        t1 = font.render("GAME OVER", True, (255, 0, 0))
        t2 = font.render("R = Retry", True, (255, 255, 255))
        t3 = font.render("H = Home", True, (255, 255, 255))      
        screen.blit(t1,(180,120))
        screen.blit(t2,(200,180))
        screen.blit(t3,(200,220))

    pygame.display.update()
    clock.tick(10)
