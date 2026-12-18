import os
import random
import pygame

pygame.init()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "image")

WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Padel game")
clock = pygame.time.Clock()

score_font = pygame.font.SysFont("arial", 64, bold=True)
win_font = pygame.font.SysFont("arial", 52, bold=True)
hint_font = pygame.font.SysFont("arial", 28)

WHITE = (230, 230, 230)
BLACK = (0, 0, 0)
LEFT_COLOR = (0, 0, 255)
RIGHT_COLOR = (255, 0, 0)
BALL_COLOR = (255, 60, 140)

WIN_SCORE = 15
PADDLE_SPEED = 9
PADDLE_MARGIN = 24
BALL_SIZE = 22
BASE_BALL_SPEED = 8
MAX_BALL_SPEED = 46

# загрузка готовых картинок 
background = pygame.image.load(os.path.join(IMAGE_DIR, "gta-6-vice-city-3840x2160-13623.jpg")).convert()
left_racket = pygame.image.load(os.path.join(IMAGE_DIR, "racket_left.png")).convert_alpha()
right_racket = pygame.image.load(os.path.join(IMAGE_DIR, "racket_right.png")).convert_alpha()

# Загрузка и запуск фоновой музыки на повтор 
pygame.mixer.music.load(os.path.join(BASE_DIR, "gta-vi-trailer-song.mp3"))
pygame.mixer.music.set_volume(0.3)
pygame.mixer.music.play(-1)


PADDLE_W, PADDLE_H = left_racket.get_size()

left_paddle = pygame.Rect(PADDLE_MARGIN, (HEIGHT - PADDLE_H) // 2, PADDLE_W, PADDLE_H)
right_paddle = pygame.Rect(WIDTH - PADDLE_MARGIN - PADDLE_W, (HEIGHT - PADDLE_H) // 2, PADDLE_W, PADDLE_H)


left_paddle.inflate_ip(-100, -40)
right_paddle.inflate_ip(-100, -40)
left_paddle.left = -30
left_paddle.right = -30


ball = pygame.Rect((WIDTH - BALL_SIZE) // 2, (HEIGHT - BALL_SIZE) // 2, BALL_SIZE, BALL_SIZE)


def reset_game(full_reset=True):
    global score_left, score_right, ball_dx, ball_dy, winner
    if full_reset:
        score_left, score_right, winner = 0, 0, None
        left_paddle.centery = right_paddle.centery = HEIGHT // 2
    ball.center = (WIDTH // 2, HEIGHT // 2)
    direction = random.choice((-1, 1)) if full_reset else (-1 if ball_dx > 0 else 1)
    ball_dx = BASE_BALL_SPEED * direction
    ball_dy = BASE_BALL_SPEED * random.choice((-1, 1))


reset_game()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and winner:
            reset_game()

    if not winner:
        keys = pygame.key.get_pressed()
        left_paddle.y += (keys[pygame.K_s] - keys[pygame.K_w]) * PADDLE_SPEED
        right_paddle.y += (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * PADDLE_SPEED
        left_paddle.clamp_ip(screen.get_rect())
        right_paddle.clamp_ip(screen.get_rect())

        ball.move_ip(ball_dx, ball_dy)

        if ball.top <= 0 or ball.bottom >= HEIGHT:
            ball_dy *= -1

        if ball.colliderect(left_paddle) and ball_dx < 0:
            ball.left = left_paddle.right
            ball_dx = min(-ball_dx * 1.05, MAX_BALL_SPEED)
        elif ball.colliderect(right_paddle) and ball_dx > 0:
            ball.right = right_paddle.left
            ball_dx = max(-ball_dx * 1.05, -MAX_BALL_SPEED)

        if ball.left <= 0:
            score_right += 1
            winner = "Правый игрок" if score_right >= WIN_SCORE else None
            if not winner:
                reset_game(full_reset=False)
        elif ball.right >= WIDTH:
            score_left += 1
            winner = "Левый игрок" if score_left >= WIN_SCORE else None
            if not winner:
                reset_game(full_reset=False)

    # Отрисовка
    screen.blit(background, (0, 0))
    for y in range(0, HEIGHT, 36):
        pygame.draw.rect(screen, WHITE, (WIDTH // 2 - 2, y, 4, 20))

    screen.blit(left_racket, left_paddle)
    screen.blit(right_racket, right_paddle)

    score_text = score_font.render(f"{score_left}   {score_right}", True, WHITE)
    screen.blit(score_text, score_text.get_rect(midtop=(WIDTH // 2, 24)))

    if not winner:
        pygame.draw.circle(screen, BALL_COLOR, ball.center, BALL_SIZE // 2)
    else:
        win_color = LEFT_COLOR if winner == "Левый игрок" else RIGHT_COLOR
        win_text = win_font.render(f"Победил {winner}!", True, win_color)
        hint_text = hint_font.render("Нажмите ПРОБЕЛ, чтобы сыграть снова", True, BLACK)
        screen.blit(win_text, win_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30)))
        screen.blit(hint_text, hint_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 42)))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
