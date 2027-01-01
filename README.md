# Omacalc in Blood

A port of [Omacalc](https://github.com/omacom/omacalc), the dead-simple
calculator for Omarchy, from Qt Quick and C++ to
[Blood](https://github.com/anomalyco/blood).

<p>
  <img width="300" alt="Omacalc in Blood with the Tokyo Night theme" src="screenshots/omacalc.png" />
  <img width="500" alt="Omacalc in Blood running on an iPad 3 with OpenGL ES 2" src="screenshots/omacalc-ipad3.jpg" />
</p>

It uses no toolkit. It speaks the protocols of Wayland and X11 itself, and D-Bus
for the settings of the desktop and for screen readers. It draws in software or,
where that is better, with the GPU, and only when something changes. The only
library it links is the C library. On Wayland, libxkbcommon is loaded with the
first key pressed. The graphics driver is loaded only if it is to draw.

Where there are both, it uses Wayland, as the original does. `QT_QPA_PLATFORM=xcb`
makes either use X11.

It looks and works like the original: the same keys, numbers, themes and 49
languages. See [Usage](https://github.com/omacom/omacalc#usage) there.

## Compared with the original

|                                 | Qt, Wayland | Port, Wayland |  Qt, X11 | Port, X11 |
|---------------------------------|------------:|--------------:|---------:|----------:|
| Program                         |      380 KB |        376 KB |          |           |
| Libraries it loads              |      123 MB |          4 MB |   123 MB |      4 MB |
| Memory (PSS and window buffer)  |       34 MB |        1.4 MB |    32 MB |    0.5 MB |
| Start to window                 |       80 ms |        4.5 ms |    82 ms |    3.6 ms |
| CPU time to start               |       87 ms |         13 ms |    87 ms |     14 ms |
| CPU time per key typed          |     1.38 ms |       0.33 ms |  1.36 ms |   0.30 ms |
| CPU time per key hovered        |     1.06 ms |       0.31 ms |  0.76 ms |   0.19 ms |
| CPU time per step of a resize   |      7.0 ms |        1.8 ms |   5.6 ms |    1.9 ms |
| CPU time when left open         |        none |          none |     none |      none |
| Draw calls per frame with a GPU |          24 |             2 |          |           |

All ran on the same x86-64 virtual machine, under Sway 1.11 without a screen or
in Xvfb with Openbox, in a 400x568 window. An X server keeps the window's picture
itself, so that is in no program's memory there. There was no GPU, so Qt (6.10.2)
drew in software too, with `QT_QUICK_BACKEND=software`. Its default is OpenGL,
which that machine has to emulate: it then took 140 MB and 200 ms to start. On a
machine with a GPU, Qt spends less CPU on drawing than that and uses the GPU
instead, which was not measured. The port was built as the package builds it, and
drew in software, its default on x86-64.

On an iPad 3 (Cortex-A9, PowerVR SGX543MP4) under labwc, version 0.1.1:

|                                     | Qt original | Port, GPU | Port, software |
|-------------------------------------|------------:|----------:|---------------:|
| Memory when left open (PSS)         |    49.8 MiB |   6.5 MiB |        1.0 MiB |
| Warm start to first picture         |    1,805 ms |    258 ms |         261 ms |
| Frames per second, with 67 keys     |             |        60 |             59 |
| CPU for that, program and labwc     |             |      20 % |           74 % |
| GPU for that                        |             |      13 % |            5 % |

The port gives its first picture to labwc after 25 to 30 ms; the rest of its
start passes in labwc. The GPU is the default there because labwc then takes the
picture without a copy: it needs 9 % of the CPU for that burst, and not 51 %.

## Install

On Omarchy, or any Arch Linux, x86-64:

    curl -LO https://github.com/alistairreay/omacalc-blood/releases/latest/download/omacalc-blood-x86_64.pkg.tar.zst
    sudo pacman -U omacalc-blood-x86_64.pkg.tar.zst

On 32-bit ARM, ARMv7 with NEON, such as the iPad 3, the same with
`omacalc-blood-armv7h.pkg.tar.zst`, and on aarch64 with
`omacalc-blood-aarch64.pkg.tar.zst`. To compile it yourself:

    git clone https://github.com/alistairreay/omacalc-blood
    cd omacalc-blood/pkgbuild
    makepkg -si

This fetches the Blood compiler for the build only and runs the tests. The
compiler keeps a cache in `~/.cache/blood`, which you can delete.

The package `omacalc-blood` takes the place of the original's package, `omacalc`:
pacman asks before it removes that one. To remove it again,
`sudo pacman -R omacalc-blood`.

`.github/workflows/package.yml` builds the packages for all three architectures
on GitHub, and adds them with their checksums to the
[release](https://github.com/alistairreay/omacalc-blood/releases) when a version
is tagged.

### 32-bit ARM

The package for ARMv7 is built on an x86-64 machine, with the
[ARMv7 port of Blood](https://github.com/alistairreay/blood/releases/tag/v0.0.26-linux-armv7-neon),
for the Cortex-A9 and its NEON:

    pkgbuild/armv7

`pkgbuild/armv7` lists what that needs. It leaves
`dist/omacalc-blood-armv7h.pkg.tar.zst`, for `sudo pacman -U` on the device. The
program is 0.74 MB: it is built for speed (`--opt 2`), because these processors
are slow.

This build draws with the GPU unless told otherwise, to keep the processor free.
Where the screen is built in upside down, as the compositor says through version
6 of `wl_surface`, the program turns its picture itself, so that the compositor
can show it without another pass. It sets `MESA_GL_PREROTATE=0` for that, or Mesa
would turn it a second time.

Version 0.1.1 has run on a real iPad 3, see above. The tests here run it under
emulation (QEMU, as a Cortex-A9), with Mesa's software driver in place of a GPU.
The aarch64 build has only run under emulation.

## Build by hand

Needs Blood 0.0.26 or newer and Clang.

    BLOOD_CPU=generic blood build -o out/omacalc --opt z --lto full --strip-blame

Without `BLOOD_CPU=generic` the result needs a fairly recent processor. Without
`--strip-blame` it is a tenth larger, and names the line of the source if it ever
crashes.

To install that:

    sudo install -Dm755 out/omacalc /usr/bin/omacalc
    sudo install -Dm644 data/omacalc.desktop -t /usr/share/applications
    sudo install -Dm644 data/omacalc.svg -t /usr/share/icons/hicolor/scalable/apps

## Drawing with the GPU

    omacalc --renderer gpu
    omacalc --renderer software

Software is the default on x86-64 and aarch64: a window that changes with a key
press costs less that way than a graphics driver in memory. On ARMv7 the GPU is.
It uses OpenGL ES 2, clears the picture and draws it with two calls. On Wayland
it hands the picture to the compositor without a copy. That needs a compositor
with version 4 of `linux-dmabuf`, such as Hyprland, Sway or GNOME, and a driver
with GBM. On X11 it draws into the window, which needs a driver that knows XCB
(`EGL_EXT_platform_xcb`), such as Mesa's. The first frame always comes from the
software, so that the window does not wait for the driver. If something is
missing, the program says what and stays with software.

With either, while one picture waits to be shown on Wayland, the next is drawn
already if there is something new. So it is ready when the compositor asks, and a
slow machine does not miss every other refresh of the screen. This takes a third
buffer, which is given back two seconds after the last change.

## Tests

    blood test

No display needed. They include the original's own tests. One compares what the
GPU draws with what the software draws, for each way the screen can be turned; it
needs Mesa and passes without checking anything where there is none.

The arithmetic was also compared with the original's own code: 1.4 million random
key presses and pasted numbers, in hundreds of locales, gave the same display and
the same expression each time.

On both kinds of display, the window was compared with the original's by
screenshots: typing in a dozen keyboard layouts, the mouse, touch, the clipboard,
sizes and scales. X11 was Xvfb, with Openbox or no window manager, and Xwayland.
It has not run on a real X11 desktop yet.

## Differences

- Of Qt's own environment variables only `QT_QPA_PLATFORM` does something, as
  above. `QT_SCALE_FACTOR`, for example, does not.
- Letters are smoothed in shades of grey. With desktop OpenGL the original tints
  their edges, for screens whose pixels are red, green and blue side by side.
- Two fingers can type at once. The original forgets both keys when a second
  finger comes down before the first is lifted.
- On keyboards where `^` is a dead key, such as German and French ones, it works
  as the power right away. The original ignores it.
- The font holds Latin and Cyrillic letters only. The word for an error in
  other scripts, such as Japanese or Arabic, is a picture made from Noto fonts,
  where Qt takes whatever font is installed.
- The window opens at the latest 50 ms after the start, also if the desktop has
  not yet said how large it wants text. The original waits up to 200 ms. If the
  answer comes later, the window takes the right size then, unless it has been
  given another one by then, as Sway does at once.
- A theme's page colour is drawn opaque, also if it has an alpha.
- Where the compositor leaves the title bar to the program (GNOME), the port
  draws its own, in the colours of the theme.
- On X11, it does not sign in with session managers. A desktop that opens the
  programs of the last session again leaves this one out.
- On X11, when the scale of the desktop changes while the window is open, its
  contents still fit. The original's are cut off.
- On X11 without a window manager, keys work while the mouse is over the window.
  The original waits until something gives it the focus.

## Layout

    src/calc, number              what the keys do; numbers, as Qt writes them
    src/locale, words             separators of each locale; the 49 languages
    src/face, theme               the window's contents, touch and keys; colours
    src/scene, text, letters,     drawing: what is where, lines of text, the
        raster, soft              outlines of the letters, pixels
    src/gpu                       the same with OpenGL ES 2
    src/main, window              the event loop; the window, on either display
    src/wayland, keyboard         Wayland, and its keys
    src/x11, xkeys, icon          X11, its keys, and the icon it wants
    src/titlebar, cursors         where the compositor draws neither
    src/watch                     the theme and the language, followed live
    src/bus, desktop, access      D-Bus: text size and dark mode, screen readers
    tools/letters.py              makes src/letters.blood from the fonts
    pkgbuild                      the Arch packages

## License

MIT, like the original, whose design, texts, icon and tests it uses. The letters
are from iA Writer Mono, under the SIL Open Font License 1.1; see
`fonts/OFL.txt`. That font is copyright Information Architects Inc. and based on
IBM Plex, copyright IBM Corp. The words in other scripts are from the Noto fonts,
copyright their authors, under the same license.
