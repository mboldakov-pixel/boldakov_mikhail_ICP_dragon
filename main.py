# This file was created by: Mikhail Boldakov
# Content inspired by: Chris Bradfield
# I do solemnly swear to create concise and informative comments

'''
The game engine consists of three (four) basic components:
Input - keys, buttons, voice, mouse, touch, breath, movement, control stick
Process - input processed (direction of control, magnitude)
Output - Draw new frames pixels, sound, haptics (senses)
(Store)

GOALS: Collect All Eggs
RULES: touching a red dragon ends the game, 6 fireballs before reload, fireballs stop at walls
FEEDBACK: egg counter, ammo counter, sound and particles when you get an egg, win/game over screen
FREEDOM: Move with WASD, run from the dragons or shoot them, slide on ice
'''

import pygame as pg
from os import path
from settings import *
from sprites import *
from utils import *
import sys

# the game class a blueprint for the whole game...
class Game:
    
    def __init__(self):
        pg.init()
        pg.mixer.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        print('game class initialized')
        self.clock = pg.time.Clock()
        self.score = 0
        self.highscore = 0

    def load_data(self, map):
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "highscore.txt")
        self.img_dir = path.join(self.game_dir, 'images')
        #sound handling
        self.snd_dir = path.join(self.game_dir, 'sounds')
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "coin_pickup.mp3"))

        self.map = Map(path.join(self.game_dir, map))

        # want to see if file exists and create if not
        try:
            with open(self.game_save_file, "x", encoding ="utf=8") as file:
                file.write(str(self.highscore))
            print("File created succesfully.")
        except FileExistsError:
            print("File already exists, No action taken.")

        #open file and try to set high score with except set high score to zero
        with open(self.game_save_file, "r") as f:
            try:
                self.highscore = int(f.read())
                print("high score set!")
            except:
                self.higshcore = 0
                print("high score is zero")

    def new(self):
        self.load_data('level1.txt')
        #resets the score and win
        self.score = 0
        self.won = False

        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_eggs = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.all_tiles = pg.sprite.Group()
        self.all_pews = pg.sprite.Group()
        # instantiate player here
        
        #print(self.map.data)
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == '1':
                    Wall(self, col, row)
                if tile == 'M':
                    Mob(self, col, row)
                if tile == 'C':
                    Egg(self, col, row)
                if tile == 'I':
                    f = FloorTile(self, col, row, CYAN)
                    f.variant = "ice"
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == 'P':
                    self.player = Player(self, col, row)
        pg.mixer.music.load(path.join(self.snd_dir, "background_music.ogg"))
        pg.mixer.music.play(loops=-1)
    def run(self):
        self.playing = True
        while self.playing:
            # sets the delta time property and runs the tick function at FPS/1000
            self.dt = self.clock.tick(FPS) / 1000
            self.events() # this gets player input
            self.update() # this updates the game
            self.draw() # this draws sprites
    
    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.running = False
                if self.score > self.highscore:
                    with open(path.join(self.game_dir, self.game_save_file), 'w') as f:
                        f.write(str(self.score))
                if self.playing:
                    self.playing = False
                self.quit()
    # this block of code handles processing of changes based on input
    def update(self):
        self.all_sprites.update()
         # lose if a dragon touches the player
        hits = pg.sprite.spritecollide(self.player, self.all_mobs, False)
        if hits:
            self.playing = False

        # win if there are no eggs left
        if len(self.all_eggs) == 0:
            self.won = True
            self.playing = False

    #method to draw texts 
    def draw_text(self, text, size, color, x, y):
        #font as arial
        font_name = pg.font.match_font('arial')
        #instantiate Font class
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)

    def draw(self):
        self.screen.fill(BLUE)
        self.all_sprites.draw(self.screen)
        # self.draw_text("Frames per second: " + str(floor(1/self.dt)), 24, WHITE, WIDTH/2, HEIGHT/4)
        self.draw_text(f"Eggs:{self.player.coins} ", 24, WHITE, WIDTH/2, HEIGHT/9)
        self.draw_text(f"High score:{self.highscore} ", 24, WHITE, WIDTH/2, HEIGHT/12)
        #displaus ammo and reloading 
        if self.player.reloading:
            self.draw_text("Reloading...", 24, YELLOW, WIDTH/2, HEIGHT/6)
        else:
            self.draw_text(f"Ammo: {self.player.ammo}/{MAX_AMMO}", 24, WHITE, WIDTH/2, HEIGHT/6)
        pg.display.flip()


#Mr.Cozort's code
    def show_start_screen(self):
        # add music for start screen here...
        self.screen.fill(BLACK)
        self.draw_text("Collect all the eggs! Don't let the red dragons touch you.", 44, GREEN, WIDTH/2, HEIGHT/3)
        self.draw_text("WASD to move f to shoot (cursor to aim), r to reload!", 48, WHITE, WIDTH/2, HEIGHT/2)
        self.draw_text("Press SPACE to start", 40, WHITE, WIDTH/2, 550)
        pg.display.flip()
        self.wait_for_key()

    def show_go_screen(self):
        #saves the score if it beats pr
        if self.score > self.highscore:
            self.highscore = self.score
            with open(self.game_save_file, 'w') as f:
                f.write(str(self.highscore))

        self.screen.fill(BLACK)
        #different titels for win/loss
        if self.won:
            self.draw_text("YOU WIN!", 100, GOLD, WIDTH/2, 150)
        else:
            self.draw_text("GAME OVER", 100, RED, WIDTH/2, 150)
        self.draw_text(f"Eggs: {self.score}", 40, WHITE, WIDTH/2, 350)
        self.draw_text(f"High score: {self.highscore}", 40, WHITE, WIDTH/2, 400)
        self.draw_text("Press SPACE to play again", 48, YELLOW, WIDTH/2, 550)
        pg.display.flip()
        self.wait_for_key()

    def wait_for_key(self):
        waiting = True
        while waiting:
            self.clock.tick(FPS)
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    waiting = False
                    self.quit()
                if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
                    waiting = False
    
    def quit(self):
        pg.quit()
        sys.exit()


if __name__ == "__main__":
    g = Game()

g.show_start_screen()

while True:
    g.new()
    g.run()

    g.show_go_screen()

pg.quit()