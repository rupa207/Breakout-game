import pygame
import random
import sys
import os

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Screen Setup
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Breakout Game")

# Colors
WHITE = (255, 255, 255)
DARK = (20, 20, 30)
RED = (255, 50, 50)
GREEN = (50, 255, 100)
BLUE = (50, 150, 255)
YELLOW = (255, 230, 0)
CYAN = (0, 255, 255)
GREY = (100,100,100)

COLORS = [RED, GREEN, BLUE, YELLOW, CYAN]

# Fonts
font = pygame.font.SysFont("Arial", 28)
big_font = pygame.font.SysFont("Arial", 48)

# Sounds
def load_sound(name):
    try:
        return pygame.mixer.Sound(name)
    except:
        return None

bounce_sound = load_sound("bounce.wav")
break_sound = load_sound("break.wav")
power_sound = load_sound("power.wav")
level_up_sound = load_sound("level_completed.wav")
highscore_sound = load_sound("highscore.wav")

# Game Variables
clock = pygame.time.Clock()
paddle = pygame.Rect(WIDTH//2 - 60, HEIGHT - 30, 120, 15)
ball = pygame.Rect(WIDTH//2 - 10, HEIGHT - 50, 20, 20)
ball_speed = [5, -5]
lives = 3
score = 0
level = 1
high_score = 0
color_index = 0
powerups = []
game_state = "intro"  # intro -> instructions -> playing -> win -> gameover

def create_bricks(rows):
    bricks = []
    for y in range(rows):
        for x in range(10):
            brick = pygame.Rect(60 + x * 70, 50 + y * 30, 60, 20)
            bricks.append(brick)
    return bricks

bricks = create_bricks(3)

def reset():
    global ball, ball_speed, paddle
    paddle.width = 120
    ball.x, ball.y = WIDTH // 2 - 10, HEIGHT - 50
    ball_speed[0] = 5 * random.choice([-1, 1])
    ball_speed[1] = -5

def draw_text(text, size, color, x, y):
    font_obj = pygame.font.SysFont("Arial", size)
    text_surf = font_obj.render(text, True, color)
    screen.blit(text_surf, (x, y))

def draw_start_screen():
    screen.fill(DARK)
    draw_text("Breakout Game", 48, YELLOW, WIDTH//2 - 150, 100)
    draw_text("Press SPACE to see Instructions", 28, WHITE, WIDTH//2 - 180, 250)
    pygame.display.flip()

def draw_instructions():
    screen.fill(DARK)
    draw_text("Instructions:", 36, GREEN, 50, 80)
    draw_text("- Move paddle with arrow keys", 28, WHITE, 50, 150)
    draw_text("- Catch falling power-ups", 28, WHITE, 50, 190)
    draw_text("- Don't let the ball fall!", 28, WHITE, 50, 230)
    draw_text("Press ENTER to Start", 30, YELLOW, 50, 350)
    pygame.display.flip()

def draw_game():
    screen.fill(DARK)
    pygame.draw.rect(screen, GREY, paddle, border_radius=10)
    pygame.draw.ellipse(screen,RED, ball)
    for brick in bricks:
        pygame.draw.rect(screen, BLUE, brick, border_radius=5)
    for p in powerups:
        pygame.draw.rect(screen, YELLOW, p, border_radius=5)
    draw_text(f"Score: {score}   Lives: {lives}   Level: {level}   High Score: {high_score}", 24, WHITE, 20, 10)
    pygame.display.flip()

def draw_win():
    screen.fill(DARK)
    draw_text("You Won This Level!", 42, GREEN, WIDTH//2 - 180, HEIGHT//2 - 50)
    pygame.display.flip()

def draw_gameover():
    screen.fill(DARK)
    draw_text("Game Over!", 42, RED, WIDTH//2 - 100, HEIGHT//2 - 60)
    draw_text("Press R to Restart", 28, WHITE, WIDTH//2 - 100, HEIGHT//2 + 10)
    pygame.display.flip()

# Main Loop
running = True
while running:
    clock.tick(60)

    if game_state == "intro":
        draw_start_screen()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                game_state = "instructions"

    elif game_state == "instructions":
        draw_instructions()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                game_state = "playing"
                reset()

    elif game_state == "playing":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and paddle.left > 0:
            paddle.move_ip(-8, 0)
        if keys[pygame.K_RIGHT] and paddle.right < WIDTH:
            paddle.move_ip(8, 0)

        ball.move_ip(*ball_speed)
        color_index += 1

        if ball.left <= 0 or ball.right >= WIDTH:
            ball_speed[0] *= -1
            if bounce_sound: bounce_sound.play()
        if ball.top <= 0:
            ball_speed[1] *= -1
            if bounce_sound: bounce_sound.play()
        if ball.colliderect(paddle):
            ball_speed[1] *= -1
            if bounce_sound: bounce_sound.play()

        for brick in bricks[:]:
            if ball.colliderect(brick):
                bricks.remove(brick)
                score += 10
                ball_speed[1] *= -1
                if break_sound: break_sound.play()
                if random.random() < 0.2:
                    powerups.append(pygame.Rect(brick.centerx - 10, brick.centery, 20, 20))

        for p in powerups[:]:
            p.move_ip(0, 3)  # slower falling powerups
            if p.colliderect(paddle):
                paddle.width += 20
                if power_sound: power_sound.play()
                powerups.remove(p)
            elif p.top > HEIGHT:
                powerups.remove(p)

        if ball.bottom > HEIGHT:
            lives -= 1
            if lives == 0:
                game_state = "gameover"
                if score > high_score:
                    high_score = score
                    if highscore_sound: highscore_sound.play()
            else:
                reset()

        if not bricks:
            game_state = "win"
            if level_up_sound: level_up_sound.play()

        draw_game()

    elif game_state == "win":
        draw_win()
        pygame.time.wait(2000)
        level += 1
        paddle.width = max(60, paddle.width - 10)
        bricks = create_bricks(2 + level)
        powerups.clear()
        reset()
        game_state = "playing"

    elif game_state == "gameover":
        draw_gameover()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                score = 0
                lives = 3
                level = 1
                bricks = create_bricks(3)
                powerups.clear()
                paddle.width = 120
                reset()
                game_state = "playing"

pygame.quit()
sys.exit()