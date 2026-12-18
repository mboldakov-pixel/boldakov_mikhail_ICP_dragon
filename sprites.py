import pygame as pg
from pygame.sprite import Sprite
from settings import *
from utils import *
from os import path
from math import *
from random import randint

vec = pg.math.Vector2

# create player class with Sprite as super Class

def collide_hit_rect(one, two):
    return one.hit_rect.colliderect(two.rect)


def collide_with_walls(sprite, group, dir):
    # check for x collision
    if dir == 'x':
        # checking to see if we've collided with hitrects
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # this line checks to see if we're to the left of the wall
            if sprite.vel.x > 0:
                # reposition the player (sprite) to the left side of the wall
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2
            if sprite.vel.x < 0:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2 
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
    if dir == 'y':
        # checking to see if we've collided with hitrects
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # this line checks to see if we're above the wall
            if sprite.vel.y > 0:
                # reposition the player (sprite) to the top of the wall
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
            if sprite.vel.y < 0:
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2 
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y

class Player(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        #this provides us with raster images for use in animation or otherwise
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        # self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        # self.vx, self.vy = 0,0
        #Acceleration for chaning velocity
        #Essential for Movement
        self.acc = vec(0,0)
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.cofric = PLAYER_FRIC
        self.hit_rect = PLAYER_HIT_RECT
        # animation stuff
        #start with current frames and last update at zero so we can cycle through animations
        self.current_frame = 0
        self.last_update = 0
        # accounting for the status pf the player
        self.jumping = False
        self.moving = False
        self.coins = 0
        self.ammo = MAX_AMMO
        # reload cooldown
        self.reload = Cooldown()
        self.reloading = False
        #1 projectile at a time
        self.f_pressed = False
        print("player instance created")
        # health bar
        self.load_images()
    # gets player input
    def get_keys(self):
        keys = pg.key.get_pressed()
        if keys[pg.K_a]:
            self.acc.x = -PLAYER_ACC
        if keys[pg.K_d]:
            self.acc.x = PLAYER_ACC
        if keys[pg.K_w]:
            self.acc.y = -PLAYER_ACC
        if keys[pg.K_s]:
            self.acc.y = PLAYER_ACC
        #dont know of this code is necessary
        if self.vel.x != 0 and self.vel.y != 0:
            self.vel *= 0.7071
        #Fires the pewpew only if player has ammo
        if keys[pg.K_f] and not self.f_pressed:
            if self.ammo > 0 and not self.reloading:
                self.pew()
                self.ammo -= 1

        self.f_pressed = keys[pg.K_f]

        #"r" now only starts the cooldown
        if keys[pg.K_r]:
            if self.ammo < MAX_AMMO and not self.reloading:
                self.reloading = True
                self.reload.event_time = pg.time.get_ticks() / 1000

        # actual reload process
        if self.reloading:
            self.reload.ticking()
            if self.reload.delta >= RELOAD_TIME:
                self.ammo = MAX_AMMO
                self.reloading = False


    def pew(self):
        mpos = pg.mouse.get_pos()
        #print(mpos)
        targetx = mpos[0]
        targety = mpos[1]
        dx = targetx - self.hit_rect.centerx
        dy = targety - self.hit_rect.centery
        angle = atan2(dx, dy)
        speed_x = 10 * sin(angle)
        speed_y = 10 * cos(angle)
        angle = atan2(dx, dy)
        PewPew(self.game, self.hit_rect.centerx, self.hit_rect.centery, TILESIZE/4, TILESIZE/4, speed_x, speed_y)
    def jump(self):
            pass
    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0,0, TILESIZE,TILESIZE), self.spritesheet.get_image(32,0, TILESIZE,TILESIZE)]
        #removes black bg
        for frame in self.idle_frames:
            frame.set_colorkey(BLACK)
    def animate(self):
        now = pg.time.get_ticks()
        if not self.jumping and not self.moving:
            # this determines when to display the next frame
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
        elif self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
            
    def update(self):
        self.animate()
        #physics/acceleration math done here
        # (0,9.8) - if side scroller
        self.acc = vec(0,0)
        self.get_keys()
        self.acc.x += self.vel.x * self.cofric
        
        self.acc.y += self.vel.y * self.cofric
        self.vel += self.acc
        # limit the maximum fall speed to prevent tunneling through tiles
        # prompted ai to prevent tunneling through tiles
        max_fall_speed = TILESIZE / max(self.game.dt, 0.001)
        self.vel.y = min(self.vel.y, max_fall_speed)
        # if abs(self.vel.x) < 0.1:
        #     self.vel.x = 0
        # if abs(self.vel.y) < 0.1:
        #     self.vel.y = 0
        # update position based on velocity and acceleration
        # used exponential calculation with game.dt to update position accurately
        self.pos += self.vel * self.game.dt + 0.5 * self.acc * (self.game.dt ** 2)
        tile_hits = pg.sprite.spritecollide(self, self.game.all_tiles, False)
        if tile_hits:
            if tile_hits[0].variant == "ice":
                self.cofric = -.001
            else:
                self.cofric = -.01
        else:
            self.cofric = PLAYER_FRIC
        #print(self.vel)


        self.rect.center = self.pos
        hits = pg.sprite.spritecollide(self, self.game.all_eggs, True)
        if hits:
            self.coins+= 1
            self.game.score += 1
            self.game.pickup_snd.play()
            for i in range(100):
                #print(f"I have {self.coins} coins")
                Particle(self.game, hits[0].rect.x, hits[0].rect.y, GREEN)
                hits[0].kill()
                #print(str(len(self.game.all_particles)))

        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center

class PewPew(Sprite):
    def __init__(self, game, x, y, w, h, sx, sy):
        self.groups = game.all_sprites, game.all_pews
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "fireball.png"))
        self.image = pg.Surface((w, h))
        self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        
        # self.radius = TILESIZE/4
        # pg.draw.circle(self.image, YELLOW, self.rect.center, self.radius)
        self.rect.x = x-(TILESIZE/2)
        self.rect.y = y-(TILESIZE/2)
        self.speed_x = sx 
        self.speed_y = sy 
        self.fired = False

    def update(self):
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y

        #kills fireball if collides with wall
        for wall in self.game.all_walls:
            if wall.rect.collidepoint(self.rect.center):
                self.kill()
        

        #Fireballs kill enemies
        if pg.sprite.spritecollide(self, self.game.all_mobs, True):
            self.kill()

        #kills fireball if it goes off screen
        if self.rect.y < 0 or self.rect.y > HEIGHT or self.rect.x < 0 or self.rect.x > WIDTH:
            self.kill()
        
class Mob(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_mobs
        Sprite.__init__(self, self.groups)
        self.game = game
        # this provides us wtih raster images for use in animation or otherwise
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = pg.Surface((TILESIZE,TILESIZE))
        self.image = self.spritesheet.get_image(64,0,TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        # self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        # self.vx, self.vy = 0,0
        self.speed = 100
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        # self.x = x * TILESIZE
        # self.y = y * TILESIZE
        # the tile the dragon is walking to
        self.target = vec(x,y) * TILESIZE
        # animation stuff
        # start with current frames and last update at zero so we can cycle through animations
        self.current_frame = 0
        self.last_update = 0
        # accounting for the states of the player
        self.jumping = False
        self.moving = False
        print("mob instance created")
        self.load_images()
    def load_images(self):
            self.idle_frames = [self.spritesheet.get_image(64,0, TILESIZE,TILESIZE), self.spritesheet.get_image(96,0, TILESIZE,TILESIZE)]
            #black bg turns see through for dragns
            for frame in self.idle_frames:
                frame.set_colorkey(BLACK)
    def animate(self):
            now = pg.time.get_ticks()
            if not self.jumping and not self.moving:
                # this determines when to display the next frame
                if now - self.last_update > 350:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                    bottom = self.rect.bottom
                    self.image = self.idle_frames[self.current_frame]
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
            elif self.moving:
                if now - self.last_update > 350:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
                    bottom = self.rect.bottom
                    self.image = self.moving_frames[self.current_frame]
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom

    #Old following movement that gets replaced by pathing guided by Claude
    # prompt used: "Walk me through making path finding for my 
    # py game so that my enemy spirtes follow my character" 
    def choose_tile(self):
        player = self.game.player
        dragon_tile = (round(self.pos.x / TILESIZE), round(self.pos.y / TILESIZE))
        player_tile = (round(player.pos.x / TILESIZE), round(player.pos.y / TILESIZE))

        # tiles in need of checking
        to_check = [dragon_tile]
        # store og tile
        came_from = {dragon_tile: dragon_tile}

        # spread out one tile at a time
        while len(to_check) > 0 and player_tile not in came_from:
            tile = to_check.pop(0)
            col, row = tile
            # all neighboring tiles up, down, left, right
            neighbors = [(col + 1, row), (col - 1, row), (col, row + 1), (col, row - 1)]
            for neighbor in neighbors:
                letter = self.game.map.data[neighbor[1]][neighbor[0]]
                # skip walls and tiles we already found
                if letter != '1' and neighbor not in came_from:
                    came_from[neighbor] = tile
                    to_check.append(neighbor)

        # go backwards from the player to find the dragon's first step
        if player_tile in came_from:
            step = player_tile
            while came_from[step] != dragon_tile:
                step = came_from[step]
            self.target = vec(step) * TILESIZE

    def update(self):
        self.animate()
        # when the dragon reaches its tile, pick a new one
        if self.pos == self.target:
            self.choose_tile()
        # take a small step toward the tile
        self.pos = self.pos.move_towards(self.target, self.speed/1.5 * self.game.dt)
        self.rect.center = self.pos

    #     # make the player follow the given object
    #     direction = vec(obj.rect.centerx - self.rect.centerx, obj.rect.centery - self.rect.centery)
    #     if direction.length() > 0:
    #         direction = direction.normalize()
    #     self.vel = direction

    # def update(self):
    #     self.animate()
    #     self.follow(self.game.player)
    #     self.pos += self.vel * self.speed * self.game.dt
    #     self.hit_rect.centerx = self.pos.x
    #     collide_with_walls(self, self.game.all_walls, 'x')
    #     self.hit_rect.centery = self.pos.y
    #     collide_with_walls(self, self.game.all_walls, 'y')
    #     self.rect.center = self.pos

class Particle(Sprite):
    def __init__(self, game, x, y,color):
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/4, TILESIZE/4))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.vel = vec(randint(-180, 180), randint(-180, 180))
        self.pos = vec(x,y)
        self.rect.center = self.pos
        self.speed = 2
        self.countdown = Cooldown()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)
        # print("I created a particle")
        # print(self.rect.x)
        # print(self.rect.y)

    def update(self):
        self.countdown.ticking()
        self.pos += self.vel * self.speed * self.game.dt
        if self.countdown.delta > 1:
            self.kill()
            #print(str(len(self.game.all_particles)))
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
        

class Wall(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "brick.png"))
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos

class FloorTile(Sprite):
    def __init__(self, game, x, y, color):
        self.groups = game.all_sprites, game.all_tiles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0) 
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
        self.variant = ""

# Egg sprite that used to be coins
class Egg(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_eggs
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "egg.png"))
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
        #creating a circle with golden color to resemble coin
        # pg.draw.circle(self.image,GOLD, (TILESIZE/2,TILESIZE/2), TILESIZE/2)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
       
        self.vel = vec(0,0)
        self.pos = vec(x,y) *TILESIZE
        self.rect.center = self.pos

    # new object type Wall that is green