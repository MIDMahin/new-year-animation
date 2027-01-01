# New Year Animation

A live Pygame animation for the turn from 2026 to 2027. Particles, the countdown, and the fireworks are drawn in a window while the script runs.

**Idea by [Sharon Teo](https://www.linkedin.com/in/sharon-teo-59039/).**

## Demo

<video src="https://raw.githubusercontent.com/MIDMahin/new-year-animation/main/animation.mp4" controls autoplay loop muted playsinline>
  Your browser does not support the video tag.
</video>

## What you will see

1. White particles fly in and form **2026**.
2. The year scatters, then a countdown runs from **10** to **1** (0.4 seconds each).
3. Six firework bursts spawn **1200** particles.
4. Those same particles gather into a gold **2027**.
5. **Happy New Year!** appears on screen.

Each phase also prints a short line in the terminal.

## Step-by-step

You need **Python 3.9 or newer**. Check with:

```bash
python --version
```

### 1. Clone the repository

```bash
git clone https://github.com/MIDMahin/new-year-animation.git
cd new-year-animation
```

### 2. Install the requirements

```bash
python -m pip install -r requirements.txt
```

That installs [pygame](https://www.pygame.org/) 2.5 or newer, the only package this project needs.

### 3. Run the animation

```bash
python new_year_animation.py
```

A 1280×720 window opens and runs at 60 frames per second.

### 4. Use the controls

| Key | Action |
| --- | --- |
| `Q` or `Esc` | Quit |
| `R` | Restart from the beginning |
| `F` | Toggle fullscreen |

## Credit

The idea for this animation comes from [Sharon Teo](https://www.linkedin.com/in/sharon-teo-59039/).
