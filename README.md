# Omacalc in Blood

A port of [Omacalc](https://github.com/omacom/omacalc), the dead-simple
calculator for Omarchy, from Qt Quick and C++ to
[Blood](https://github.com/anomalyco/blood).

<img width="400" alt="Omacalc in Blood with the Tokyo Night theme" src="screenshots/omacalc.png" />

It uses no toolkit. It speaks the Wayland protocol itself, and D-Bus for the
settings of the desktop and for screen readers. It draws in software or, where
that is better, with the GPU, and only when something changes. The only library
it links is the C library. libxkbcommon is loaded with the first key pressed,
and the graphics driver only if it is to draw.

It looks and works like the original: the same keys, numbers, themes and 49
languages. See [Usage](https://github.com/omacom/omacalc#usage) there.

## Compared with the original

|                                      | Qt original | This port |
|--------------------------------------|------------:|----------:|
| Program                              |      380 KB |    333 KB |
| Libraries it loads                   |      123 MB |      4 MB |
| Memory (PSS), with the window buffer |       35 MB |    1.5 MB |
| Start to window                      |       88 ms |      5 ms |
| CPU time to start                    |       91 ms |     15 ms |
| CPU time per key typed               |     1.49 ms |   0.35 ms |
| CPU time per key hovered             |     1.08 ms |   0.30 ms |
| CPU time per step of a resize        |      7.0 ms |    1.8 ms |
| CPU time when left open              |        none |      none |
| Draw calls per frame with a GPU      |          24 |         2 |

Both ran on the same x86-64 virtual machine, under Sway 1.11 without a screen,
in a 400x568 window. There was no GPU, so Qt (6.10.2) drew in software too, with
`QT_QUICK_BACKEND=software`. Its default is OpenGL, which that machine has to
emulate: it then took 140 MB and 233 ms to start. On a machine with a GPU, Qt
spends less CPU on drawing than that and uses the GPU instead, which was not
measured. The port was built as the package builds it, and drew in software, its
default on x86-64.

## Install

On Omarchy, or any Arch Linux, x86-64:

    curl -LO https://github.com/alistairreay/omacalc-blood/releases/latest/download/omacalc-blood-x86_64.pkg.tar.zst
    sudo pacman -U omacalc-blood-x86_64.pkg.tar.zst

On 32-bit ARM, ARMv7 with NEON, such as the third iPad, the same with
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
program is 0.67 MB: it is built for speed (`--opt 2`), because these processors
are slow.

This build draws with the GPU unless told otherwise, to keep the processor free.
Where the screen is built in upside down, as the compositor says through version
6 of `wl_surface`, the program turns its picture itself, so that the compositor
can show it without another pass. It sets `MESA_GL_PREROTATE=0` for that, or Mesa
would turn it a second time.

It has been run under emulation (QEMU, as a Cortex-A9), with Mesa's software
driver in place of a GPU. It has not run on a real iPad yet.
The aarch64 build has only run under emulation too.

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
It uses OpenGL ES 2, clears the picture and draws it with two calls, and hands it
to the compositor without a copy. That needs a compositor with version 4 of
`linux-dmabuf`, such as Hyprland, Sway or GNOME, and a driver with GBM. The first
frame always comes from the software, so that the window does not wait for the
driver. If something is missing, the program says what and stays with software.

## Tests

    blood test

No display needed. They include the original's own tests. One compares what the
GPU draws with what the software draws, for each way the screen can be turned; it
needs Mesa and passes without checking anything where there is none.

The arithmetic was also compared with the original's own code: 1.4 million random
key presses and pasted numbers, in hundreds of locales, gave the same display and
the same expression each time.

## Differences

- Wayland only. The original also runs on X11, through Qt.
- Qt's own environment variables, such as `QT_SCALE_FACTOR`, do nothing.
- Two fingers can type at once. The original forgets both keys when a second
  finger comes down before the first is lifted.
- On keyboards where `^` is a dead key, such as German and French ones, it works
  as the power right away. The original ignores it.
- The font holds Latin and Cyrillic letters only. The word for an error in
  other scripts, such as Japanese or Arabic, is a picture made from Noto fonts,
  where Qt takes whatever font is installed.
- A theme's page colour is drawn opaque, also if it has an alpha.
- Where the compositor leaves the title bar to the program (GNOME), the port
  draws its own, in the colours of the theme.

## Layout

    src/calc, number              what the keys do; numbers, as Qt writes them
    src/locale, words             separators of each locale; the 49 languages
    src/face, theme               the window's contents, touch and keys; colours
    src/scene, text, letters,     drawing: what is where, lines of text, the
        raster, soft              outlines of the letters, pixels
    src/gpu                       the same with OpenGL ES 2
    src/wayland, keyboard, main   the window, the keys, the event loop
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
