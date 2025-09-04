import pygame
import math
import random
import asyncio

class Bullet(pygame.sprite.Sprite):
    def __init__(self, start_pos, target_pos, speed):
        super().__init__()
        self.image = pygame.Surface((5,15))
        self.image.fill((255, 255, 0)) # Yellow bullet
        self.rect = self.image.get_rect(center=start_pos)

        dx = target_pos[0] - start_pos[0]
        dy = target_pos[1] - start_pos[1]
        dist = math.hypot(dx, dy)

        if dist > 0:
            self.vel_x = (dx / dist) * speed
            self.vel_y = (dy / dist) * speed
        else:
            self.vel_x = 0
            self.vel_y = 0

    def update(self):
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y

        if not pygame.Rect(0, 0, 1280, 720).colliderect(self.rect):
            self.kill()

class enemy_spawn(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50,50))
        self.image.fill((0, 0, 0)) # Black enemy
        spawn_y = random.choice([0,720])
        self.rect = self.image.get_rect(center=(random.randint(50,1200),spawn_y))
        self.speed = random.randint(1,5)
        self.direction = 1 if spawn_y == 0 else -1

    def update(self):
        self.rect.y += self.speed * self.direction
        if self.rect.bottom < 0 or self.rect.top > 720:
            self.kill()

class Player(pygame.sprite.Sprite):
    def __init__(self, x=590, y=360):
        super().__init__()
        self.image = pygame.Surface((60, 60), pygame.SRCALPHA)
        self.image.fill((255, 255, 255)) # White ship
        self.rect = self.image.get_rect(topleft=(x, y))
        self.speed = 5

    def update(self, keys):
        # Horizontal movement
        if keys[pygame.K_LEFT] and self.rect.x in range(5, 1200):
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.x in range(5, 1200):
            self.rect.x += self.speed
        elif self.rect.x <= 5:
            self.rect.x = 6
        elif self.rect.x >= 1200:
            self.rect.x = 1199

        # Vertical movement
        if keys[pygame.K_UP] and self.rect.y in range(5, 595):
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN] and self.rect.y in range(5, 595):
            self.rect.y += self.speed
        elif self.rect.y <= 5:
            self.rect.y = 6
        elif self.rect.y >= 595:
            self.rect.y = 594

    def get_gun_position(self):
        # Returns the center top of the ship for bullet spawn
        return (self.rect.x + 30, self.rect.y)

def get_touch_direction(touch_pos, player_rect):
    px, py = player_rect.center
    tx, ty = touch_pos
    dx = tx - px
    dy = ty - py
    direction = {"left": False, "right": False, "up": False, "down": False}
    if abs(dx) > abs(dy):
        if dx < 0:
            direction["left"] = True
        else:
            direction["right"] = True
    else:
        if dy < 0:
            direction["up"] = True
        else:
            direction["down"] = True
    return direction

def show_start_screen(screen):
    font = pygame.font.Font(None, 72)
    title_text = font.render("Space Shooter", True, (255, 255, 255))
    prompt_text = pygame.font.Font(None, 36).render("Press any key or tap to start", True, (255, 255, 255))
    screen.fill((42, 0, 115))
    screen.blit(title_text, (screen.get_width()//2 - title_text.get_width()//2, 250))
    screen.blit(prompt_text, (screen.get_width()//2 - prompt_text.get_width()//2, 350))
    pygame.display.flip()

def death_screen(screen, score):
    font = pygame.font.Font(None, 72)
    death_text = font.render("Game Over", True, (255, 0, 0))
    score_text = pygame.font.Font(None, 36).render(f"Final Score: {score}", True, (255, 255, 255))
    prompt_text = pygame.font.Font(None, 36).render("Press any key or tap to restart", True, (255, 255, 255))
    screen.fill((0, 0, 0))
    screen.blit(death_text, (screen.get_width()//2 - death_text.get_width()//2, 250))
    screen.blit(score_text, (screen.get_width()//2 - score_text.get_width()//2, 350))
    screen.blit(prompt_text, (screen.get_width()//2 - prompt_text.get_width()//2, 450))
    pygame.display.flip()

async def main():
    pygame.init()
    bullets = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    player = Player()
    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("Space Shooter-ICM 2025")
    running = True

    bullet_timer = 0
    bullet_interval = 7
    enemy_timer = 0
    enemy_interval = 12
    score = 0

    game_state = "start"
    touch_direction = {"left": False, "right": False, "up": False, "down": False}

    while running:
        keys = pygame.key.get_pressed()
        touch_direction = {"left": False, "right": False, "up": False, "down": False}

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.FINGERDOWN or event.type == pygame.FINGERMOTION:
                tx = int(event.x * screen.get_width())
                ty = int(event.y * screen.get_height())
                touch_direction = get_touch_direction((tx, ty), player.rect)

            if game_state == "start":
                if event.type == pygame.KEYDOWN or event.type == pygame.FINGERDOWN:
                    game_state = "playing"

            elif game_state == "death":
                if event.type == pygame.KEYDOWN or event.type == pygame.FINGERDOWN:
                    score = 0
                    enemies.empty()
                    bullets.empty()
                    player.rect.topleft = (590, 360)
                    bullet_interval = 7
                    enemy_interval = 12
                    game_state = "playing"

        if game_state == "start":
            show_start_screen(screen)

        elif game_state == "playing":
            collisions_kill_enemy = pygame.sprite.groupcollide(bullets, enemies, True, True)
            collisions_die = pygame.sprite.spritecollide(player, enemies, True)

            if any(touch_direction.values()):
                class FakeKeys:
                    def __getitem__(self, key):
                        if key == pygame.K_LEFT:
                            return touch_direction["left"]
                        if key == pygame.K_RIGHT:
                            return touch_direction["right"]
                        if key == pygame.K_UP:
                            return touch_direction["up"]
                        if key == pygame.K_DOWN:
                            return touch_direction["down"]
                        return False
                player.update(FakeKeys())
            else:
                player.update(keys)

            bullets.update()
            enemies.update()

            screen.fill((42, 0, 115))
            screen.blit(player.image, player.rect)

            bullet_timer += 1
            if bullet_timer >= bullet_interval:
                start_pos = player.get_gun_position()
                target_pos = (start_pos[0], start_pos[1] - 100)
                bullet = Bullet(start_pos, target_pos, speed=20)
                bullets.add(bullet)
                bullet_timer = 0

            enemy_timer += 1
            if enemy_timer >= enemy_interval:
                enemy = enemy_spawn()
                enemies.add(enemy)
                enemy_timer = 0

            for bullet, hit_enemy in collisions_kill_enemy.items():
                for enemy in hit_enemy:
                    score += 10
                    if score >= 100:
                        enemy_interval = max(2, enemy_interval - (10/score))
                        bullet_interval = max(1, bullet_interval - (10/score)*0.5)

            if collisions_die:
                game_state = "death"

            bullets.draw(screen)
            enemies.draw(screen)

            font = pygame.font.Font(None, 36)
            score_text = font.render(f"Score: {score} ", True, (255, 255, 255))
            level_text = font.render(f"Level: {(score//100)+1} ", True, (255, 255, 255))
            spawn_text = font.render(f"Enemy Interval: {enemy_interval:.2f} ", True, (255, 255, 255))

            screen.blit(score_text, (10, 10))
            screen.blit(level_text, (10, 50))
            screen.blit(spawn_text, (10, 90))
            pygame.display.flip()

        elif game_state == "death":
            death_screen(screen, score)

        await asyncio.sleep(0)

    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())