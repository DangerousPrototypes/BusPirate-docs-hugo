+++
weight = 10020
title = 'Terminal Games'
description = 'Retro electronics-themed games in the Bus Pirate serial terminal'
toc = true
+++

Neon colors, real-time action, and enough blinking cursors to make your scope jealous. Arcade Pirate is a collection of games playable directly in a Bus Pirate serial terminal.

All games can be started in any mode where global commands are available. Use at least an 80×24 VT100-compatible terminal with ANSI color. Type the command, press Enter, and use **q** to quit. For the current in-firmware description, run `<command> -h`.

## Quick reference

{{% readfile "/_common/terminal-games-summary.md" %}}

## Arcade

White-knuckle action at terminal speed.

### Snake — `snake`

![](/images/docs/terminal-games/snake.jpg)

Pilot a colossal circuit-trace serpent through cyberspace, devouring food pellets to grow ever longer. The board wraps toroidally — fly off one edge and you come screaming out the other. One wrong turn into your own tail and it is game over.

| | |
|---|---|
| **Run** | `snake` |
| **Controls** | WASD or arrow keys to steer, **q** to quit |
| **Objective** | Eat as much food as possible without colliding with yourself |

### Bricks — `bricks`

![](/images/docs/terminal-games/bricks.jpg)

Wield an electrified paddle and smash through a towering wall of electronic components. Capacitors explode, resistors shatter, and ICs crack in showers of sparks. Do not let the ball hit the floor.

| | |
|---|---|
| **Run** | `bricks` |
| **Controls** | **A**/**D** or left/right arrows to move, **q** to quit |
| **Objective** | Clear all bricks without losing the ball |

### Worm — `worm`

![](/images/docs/terminal-games/worm.jpg)

BSD worm gone nuclear. Food pellets are numbered 1-9 — eat a 9 and your worm explodes in length like a freight train. Plan ahead or get buried in your own tail.

| | |
|---|---|
| **Run** | `worm` |
| **Controls** | WASD or arrow keys to steer, **q** to quit |
| **Objective** | Eat numbered food and survive as long as possible |

### Wire Trace — `trace`

![](/images/docs/terminal-games/trace.jpg)

Race your probe through a labyrinth of glowing copper PCB traces. Collect solder blobs like treasure, dodge screaming magic-smoke monsters with glowing eyes, and punch through vias to teleport across the board. The maze grows deadlier every level.

| | |
|---|---|
| **Run** | `trace` |
| **Controls** | WASD or arrow keys to move, **q** to quit |
| **Objective** | Reach G from S, collect solder blobs for bonus points, and avoid sparks |

### Protocol Invaders — `invaders`

![](/images/docs/terminal-games/invaders.jpg)

Formations of corrupted data packets — `0xDEAD`, `NAK`, `CRC!` — descend toward your crumbling capacitor barriers. Fire your beam cannon upward and blast them before they land. The barriers are degrading. The packets are winning. Almost.

| | |
|---|---|
| **Run** | `invaders` |
| **Controls** | Left/right arrows to move, **space** to fire, **q** to quit |
| **Objective** | Destroy all enemy packets before they land |

## Side-Scrollers and Runners

The world is moving. React or you are dead.

### PCB Run — `pcbrun`

![](/images/docs/terminal-games/pcbrun.jpg)

Hurtle across the surface of a massive PCB at breakneck speed. Resistors, capacitors, and ICs come screaming toward you — jump or get flattened. Speed increases until your reflexes give out.

| | |
|---|---|
| **Run** | `pcbrun` |
| **Controls** | **Space** or **Up** to jump, **q** to quit |
| **Objective** | Survive as long as possible |

### Signal Rider — `sigride`

![](/images/docs/terminal-games/sigride.jpg)

Surf a rolling wall of oscilloscope waveform energy. Dodge erupting EMI spike towers, crackling ground-fault geysers, and noise artifacts. Grab clean signal pickups to keep your score climbing.

| | |
|---|---|
| **Run** | `sigride` |
| **Controls** | Up/down arrows to change lane, left/right arrows to nudge, **q** to quit |
| **Objective** | Ride the signal as far as possible without hitting hazards |

The display is an oscilloscope-style scrolling grid with three signal lanes:

- **HI** (yellow) — logic high.
- **Z** (dim) — tri-state / middle lane.
- **LO** (green) — logic low.

You are `@`, surfing the waveform. Ride the correct lane for bonus points.

| Hazard | Character | Color | Threat |
|--------|-----------|-------|--------|
| Noise spike | `~` | Red | Damages you if you occupy that lane |
| Ground fault | `G` | Red | Deadly only on the LOW lane |
| Ringing | `W` | Yellow | Deadly only on the HIGH lane |
| EMI burst | `#` + `:` | Magenta | Fills the entire column |
| Bonus edge | `+` | Green | Pickup worth 25 points |

Speed increases every 100 points. Getting hit gives 20 frames of blinking invulnerability. Drifting off the left edge costs a life. The game ends with `SIGNAL LOST — Waveform flatlined.`

### Crossflash — `xflash`

![](/images/docs/terminal-games/xflash.jpg)

Dodge between lanes of protocol traffic on a logic-analyzer battlefield — SPI clocks like freight trains, I2C bursts like electric eels, and UART packets like screaming rockets. Reach the golden target columns or get clocked.

| | |
|---|---|
| **Run** | `xflash` |
| **Controls** | Arrow keys to move, **q** to quit |
| **Objective** | Cross every bus lane and reach every target column |

## Platformer

### Stack Overflow — `stkover`

![](/images/docs/terminal-games/stkover.jpg)

Bounce skyward through an endless vertical gauntlet of PCB platforms — decoupling caps, test points, solder pads, and moving headers. Your probe auto-bounces on landing; steer left and right to climb. Miss a platform and plummet into the void.

| | |
|---|---|
| **Run** | `stkover` |
| **Controls** | Left/right arrows to move, **q** to quit |
| **Objective** | Climb as high as possible |

## Roguelike

### Rogue Probe — `rogue`

![](/images/docs/terminal-games/rogue.jpg)

Descend into a procedurally generated dungeon carved from silicon inside an IC die. Battle latch-up demons crackling with ESD lightning, explore rooms connected by circuit traces, find the firmware dump, and fight your way out through the bond pad. Turn-based. Permadeath. No mercy.

| | |
|---|---|
| **Run** | `rogue` |
| **Controls** | WASD or arrow keys to move/attack, **space** to wait, **q** to quit |
| **Objective** | Find the firmware dump on the final floor and escape alive |

## Puzzles

### 2048 — `2048`

![](/images/docs/terminal-games/2048.jpg)

Slide numbered tiles across a 4×4 grid. Matching tiles collide, merge, and double. Reach the blazing 2048 tile to win, or keep pushing into the infinite.

| | |
|---|---|
| **Run** | `2048` |
| **Controls** | WASD or arrow keys to slide, **r** to restart, **q** to quit |
| **Objective** | Merge tiles to reach 2048 |

### Mine Sweep — `mines`

![](/images/docs/terminal-games/mines.jpg)

Sweep an enormous minefield honeycombed with hidden explosives. Numbers reveal how many mines lurk in adjacent cells. One wrong move and the board detonates.

| | |
|---|---|
| **Run** | `mines` |
| **Controls** | WASD or arrow keys to move, **space**/**Enter** to reveal, **f** to flag, **r** to restart, **q** to quit |
| **Objective** | Reveal every safe cell without hitting a mine |

## Board and Strategy

### Tic-Tac-Toe — `ttt`

![](/images/docs/terminal-games/ttt.jpg)

Face a minimax AI across a 3×3 grid. The AI already knows you cannot win. Play anyway.

| | |
|---|---|
| **Run** | `ttt` |
| **Controls** | **1-9** in numpad layout, **r** to restart, **q** to quit |
| **Objective** | Get three in a row |

### Drop Four — `drop4`

![](/images/docs/terminal-games/drop4.jpg)

Hurl glowing discs into a seven-column arena. Connect four horizontally, vertically, or diagonally before the CPU opponent's look-ahead AI.

| | |
|---|---|
| **Run** | `drop4` |
| **Controls** | **1-7**, or arrow keys plus **Enter**, to drop a disc; **r** to restart; **q** to quit |
| **Objective** | Connect four discs before the CPU |

### Fleet — `fleet`

![](/images/docs/terminal-games/fleet.jpg)

Call coordinates into the void and pray for a hit. Five enemy ships lurk somewhere on a 10×10 ocean grid. Sink them all.

| | |
|---|---|
| **Run** | `fleet` |
| **Controls** | Arrow keys to aim, **space**/**Enter** to fire, **r** to restart, **q** to quit |
| **Objective** | Sink all five ships |

## Educational

### Logic Gates — `gates`

![](/images/docs/terminal-games/gates.jpg)

A countdown timer blazes overhead. Truth tables materialize and you must choose the matching logic expression: AND, OR, XOR, and inverted gates. Difficulty escalates.

| | |
|---|---|
| **Run** | `gates` |
| **Controls** | **1-4** to answer, **q** to quit |
| **Objective** | Answer as many questions as possible before time expires |

### Crypto Crack — `crack`

![](/images/docs/terminal-games/crack.jpg)

Intercepted ciphertext cascades across your terminal — Caesar wheels, XOR masks, hex streams, and binary waterfalls. Decode them before the timer reaches zero.

| | |
|---|---|
| **Run** | `crack` |
| **Controls** | Type the answer and press **Enter**, **q** to quit |
| **Objective** | Decode as many ciphers as possible |

## Simulation

### Game of Life — `life`

![](/images/docs/terminal-games/life.jpg)

Watch gliders, oscillators, and still-life patterns emerge, live, and die on an infinite grid.

| | |
|---|---|
| **Run** | `life` |
| **Controls** | **Space** to pause/resume, **r** to randomize, **c** to clear, **+**/**−** to change speed, **q** to quit |
| **Objective** | Observe and experiment with emergent cellular patterns |

## Word Game

### Hangman — `hangman`

![](/images/docs/terminal-games/hangman.jpg)

The gallows are made of soldering iron and copper wire. Incomplete words glow in oscilloscope traces — MOSFET, BUSPIRATE, CHIPSELECT — with blank spaces waiting to be filled.

| | |
|---|---|
| **Run** | `hangman` |
| **Controls** | **a-z** to guess, **q** to quit |
| **Objective** | Guess the word before the drawing is complete |

## Source

The latest descriptions and retro artwork are based on the [Arcade Pirate forum announcement](https://forum.buspirate.com/t/arcade-pirate-retro-games-in-the-latest-experimental-build/1447).

## Get a Bus Pirate

{{% readfile "/_common/_footer/_footer-get.md" %}}

### Community

{{% readfile "/_common/_footer/_footer-community.md" %}}

### Documentation

{{% readfile "/_common/_footer/_footer-docs.md" %}}
