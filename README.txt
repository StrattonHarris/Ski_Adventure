SKI ADVENTURE - LEVEL 1 SETUP

This project is a copy of the course starter code. The original files in
Downloads have not been changed. Run level1.py to play the ski course.
Install pygame in the project's Python interpreter if it is not installed.

Use the arrow keys to move. Touch the blue flag to start, avoid trees and
rocks and moving snowboarders as you wind through the gaps, then
touch the red flag to finish. Movement is free before starting.
The standalone result window closes on a key press or when you close it.

Level 2 (level2.py) is a slalom race. Steer with the left and right arrow
keys and ski between the two flags of every gate. Gates alternate red and
blue and are worth 100 points each. The course gets faster as you go, and
missing 4 gates loses the race.

Level 3 (level3.py) is an avalanche escape. Steer with the left and right
arrow keys, dodge the trees, rocks and snowboarders, and grab the gold
speed boosts to stay ahead of the avalanche until you reach the lodge.

Move to or click the blue flag to start Level 2 or Level 3; SPACE also starts
them. Press SPACE to continue after a level. Run
level2.py or level3.py to play one level on its own. ski_common.py holds
the skier steering, snow background and collision test that Levels 2 and
3 share, based on Level 1.

Run game.py to play the whole game. It runs Level 1, then Level 2, then
Level 3, and stops at the first level you fail. The win/loss screens show
the result in a game window. The example images
at the project root are for the course example only; replace them in
your own game, as the assignment requires.

Ski artwork: Tiny Ski by Kenney, CC0.
https://kenney.nl/assets/tiny-ski
Skier, snowboarder, tree and rock: Twemoji, CC BY 4.0,
https://github.com/jdecked/twemoji ; https://creativecommons.org/licenses/by/4.0/
Images scaled for the game. Twemoji graphics copyright 2020 Twitter, Inc.
The artwork is in assets/tiny_ski; Preview.png shows the available tiles.
Tiles are 16 by 16 pixels. Use pygame.transform.scale for larger pixel art.
The lodge, speed boosts and avalanche in Level 3 are drawn in code.
AI assistance: ChatGPT organized the project and implemented Level 1.
Claude implemented Levels 2 and 3 (level2.py, level3.py, ski_common.py).
ChatGPT adjusted the difficulty and graphics in Levels 2 and 3.
ChatGPT also simplified parts of the movement and collision code.
Add any further acknowledgments required by your instructor.
