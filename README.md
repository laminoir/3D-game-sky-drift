# SkyDrift: Infinite

A 3D flight game built with **Python and PyOpenGL** (OpenGL + GLUT). Pilot a fighter jet through an endless world, either collecting gems or fighting enemy planes and a giant boss.

SkyDrift is a university computer graphics project.

## Game modes
- **GEM** (`G`): fly through the world and collect treasure while avoiding mines.
- **FIGHT** (`F`): shoot down enemy planes with guns and limited missiles. After enough kills, a giant boss appears.

## Controls
| Input | Action |
| --- | --- |
| Arrow keys | Move between lanes and change altitude |
| Left mouse button | Fire machine gun (FIGHT mode) |
| Right mouse button | Fire a missile (limited) |
| `V` | Toggle first-person cockpit view |
| `D` / `N` | Day / night |
| `B` | Toggle boost |
| `C` | Auto-pilot cheat mode |
| `I` | Invincibility cheat |
| `M` | Unlimited missiles cheat |
| `Q` / `Esc` | Quit |

Health is a hull value; the on-screen HUD shows score, hull and missiles, and a console log of events.

## Run it
```bash
pip install PyOpenGL PyOpenGL_accelerate
python3 skydrift.py
```
Requires a system with OpenGL and GLUT (FreeGLUT on Linux, built in on macOS and Windows with the PyOpenGL wheels).

## Tech
Python, PyOpenGL, GLUT, procedural scenery (infinite terrain, clouds, trees, stars).
