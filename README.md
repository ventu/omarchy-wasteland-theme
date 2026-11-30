# Wasteland

A dark, worn-in post-apocalyptic theme for [Omarchy](https://omarchy.org).
Think dusty olive, rust and amber instead of the usual bright phosphor green.
It's an original theme, inspired by retro-futurist wasteland games.

![Wasteland desktop](preview.png)

At its core, it's a regular Omarchy theme: a `colors.toml`, an original
wallpaper and an icon set, and that's all you need. If you want to go all in,
the **optional extras** in `extras/` also dress up your lock screen,
screensaver, login and bar. Everything is kept light on purpose, with no blur,
transparency or shaders, so your laptop stays cool and quiet.

## Install the theme

    omarchy theme install https://github.com/ventu/omarchy-wasteland-theme

Or use **Install > Style > Theme** in the Omarchy menu and paste the URL.
The theme shows up as **Wasteland** in the theme picker (`Super + Ctrl + T`).

That's it for the core theme. Your terminal, Hyprland borders, btop, Neovim,
Chromium, VS Code and the Omarchy shell all pick up the new colors
automatically.

## Optional extras

| | |
|---|---|
| ![Lock screen](images/lock.png) | ![Screensaver](images/screensaver.png) |
| **Pip-Boy lock screen.** PIP-OS styling with the Vault Boy mascot. The screen switches off like an old CRT when you lock it and flickers back to life when you unlock. The status line is live: HP is free memory, AP is idle CPU, RAD is your hottest temperature sensor in °C, and PWR shows battery charge (CHRG / BATT / FULL). | **Overseer screensaver.** Terminal logs slowly type themselves out next to a radiation symbol, and it barely touches your CPU. |
| ![Boot animation](images/boot.png) | ![Boot splash](images/boot-splash.png) |
| **Boot animation** that plays after you log in (press any key to skip it). | It finishes on a splash screen, then your desktop powers on. |

**Bar:** Workspaces 1-5 turn into STAT / INV / DATA / MAP / RADIO tabs (you
can rename them, see [Customize tab names](#customize-tab-names)). A rust-colored
line runs under the bar, the Omarchy logo becomes a radiation symbol (it's
still your menu button), and the clock reads like `15.NOV.2026 13:37`.

![Bar, left](images/bar-left.png)
![Bar, clock](images/bar-clock.png)

The extras only kick in while Wasteland is your active theme. Switch to any
other theme and Omarchy's normal lock screen (minus the blur), screensaver,
workspaces, clock and logo come right back on their own.

### Install the extras

You'll need Omarchy 4.5 or newer. I've tested it on Omarchy 4.5.0-3 with
Hyprland 0.56, on a MacBook Pro and a Lenovo laptop. Install the theme first,
then run:

    bash ~/.config/omarchy/themes/wasteland/extras/install.sh

Here's what the installer does, so there are no surprises:

- It won't run as root (you don't need sudo), while your screen is locked, or
  while the Omarchy shell isn't responding.
- It stops if you already have another lock or idle plugin enabled (your own
  copy of `omarchy.lock` or `omarchy.idle`, say), because two would run side by
  side. It tells you which one and how to turn it off.
- It tells you if PyGObject (`python-gobject`) is missing. Only the CRT
  power-off before shutdown and reboot needs it.
- Before changing anything, it backs up whatever it replaces to `~/.local/state/omarchy/wasteland-backups/<timestamp>/`.
- It copies five shell plugins into `~/.config/omarchy/plugins/` (`wasteland.lock`,
  `wasteland.idle`, `wasteland.workspaces`, `wasteland.clock` and
  `wasteland.menubutton`) and turns them on with `omarchy plugin enable`.
  Omarchy updates its own `shell.json`; the installer never touches it.
- It adds a hook at `~/.config/omarchy/hooks/theme-set.d/20-wasteland-extras`
  that turns the extras on and off as you switch themes.
- It adds `~/.config/hypr/wasteland.lua` for the boot animation and CRT effects,
  plus a single `require("hypr.wasteland")` line at the end of
  `~/.config/hypr/hyprland.lua`.
- It links `~/.local/bin/wasteland-boot` and `~/.local/bin/wasteland-update`.
- It puts your on/off switches in `~/.config/omarchy/wasteland/features.conf`.

### Keep it up to date

One command gets the latest Wasteland from GitHub and reinstalls the extras:

    wasteland-update            # shows what's new, asks, then updates
    wasteland-update --check    # only tells you whether an update is waiting

It backs up the theme folder first, only fast-forwards (it stops if you've
edited files in the theme folder), won't run while your screen is locked, and
then runs the installer for you. Run it on each machine you use Wasteland on.

You don't have to remember to check: once a day, after you log in or switch to
Wasteland, the extras quietly ask GitHub whether there's something new (a
single `git fetch`). If there is, you get a notification with an **Update**
button that opens a terminal and runs `wasteland-update`. Each new version is
announced once. Don't want it? Set `UPDATE_CHECK=0` in your `features.conf`.
Details go to `journalctl --user -t wasteland-update-check`.

![Update notification](images/update-notification.png)

With Do Not Disturb on, the notification goes quietly into your notification
list instead of popping up; the Update button still works from there.

If you update with `omarchy theme update` instead, run the installer again
afterwards (or just `wasteland-update`). If you forget, you'll get a
notification the next time you switch to Wasteland.

#### Installed before automatic updates? Update once by hand

`wasteland-update` and the daily update check arrived in extras 1.1.1. If you
installed Wasteland before that, your machine doesn't have them yet and won't
tell you about new versions. To see which version you have:

    cat ~/.config/omarchy/wasteland/installed-version

If that prints `1.1.1` or newer, you're set: just run `wasteland-update`. If it
prints `1.1.0`, or "No such file" (that means 1.0), update once by hand. Make
sure your screen is unlocked, then:

    omarchy theme update
    bash ~/.config/omarchy/themes/wasteland/extras/install.sh

That's it. From then on `wasteland-update` and the update notification take
care of it. Your `features.conf` settings and tab names stay as they are.

If `omarchy theme update` doesn't print `Updating: wasteland`, your theme folder
was copied rather than installed with `omarchy theme install`, so it can't
update itself. (Check with `ls ~/.config/omarchy/themes/wasteland/.git`: "No
such file" means it was copied.) Swap it for a fresh copy.
The old one moves to your home folder (not next to the others, where Omarchy
would list it as a theme), and the installer backs up everything else:

    mv ~/.config/omarchy/themes/wasteland ~/wasteland-theme-old-$(date +%Y%m%d)
    git clone https://github.com/ventu/omarchy-wasteland-theme ~/.config/omarchy/themes/wasteland
    bash ~/.config/omarchy/themes/wasteland/extras/install.sh

Once everything works, you can delete the `~/wasteland-theme-old-*` folder.

The extras also check that a lock screen is running: at login, after every
theme switch and at the end of the install. If `wasteland.lock` ever fails to
load (after a big Omarchy update, say), Omarchy's own lock screen is turned
back on and you get a notification, so your screen never goes without a lock.
Details go to `journalctl --user -t wasteland-lock-check`.

### Zone wallpapers and auras

Besides the classic green wasteland, the theme comes with six zone
wallpapers. Each one is loosely inspired by the mood of a faction from the
Fallout games. They're original artwork: no game art, logos or emblems.

| Wallpaper | Aura | Inspired by |
|---|---|---|
| Steel Order | gunmetal and crimson, riveted chevron shield | Brotherhood of Steel |
| Desert Republic | sand and faded navy, tattered banner at sundown | NCR |
| Bronze Legion | oxblood and bronze, laurels and columns | Caesar's Legion |
| Shadow Directorate | black and cold blue, radar scope | Enclave |
| Harbor Militia | night navy and cream, radio mast and flare | Minutemen |
| Clean Room | black-teal and white, hex lab grid | Institute |

Pick one with Omarchy's background switcher like any other wallpaper. With
the extras installed, the lock screen, bar tabs, status strip, clock and
trefoil menu button take on that zone's colours (its *aura*) right away, and
go back to green when you switch back to `wasteland.png`. Set `AURA=0` in your
`features.conf` to keep them green with any wallpaper.

The wallpapers are drawn by `tools/make-zone-wallpapers.py` from the colours
in `extras/auras.conf`. Change a colour there and run the script to redraw them.

### Turn off the extras you don't want

Don't love one of the effects? Open `~/.config/omarchy/wasteland/features.conf`
and set it to `0`:

    BOOT=1          # boot animation after login
    LOCK_VIEW=1     # Pip-Boy lock screen (0 = Omarchy-style lock, no blur)
    CRT=1           # tube-TV power-off/on: lock, unlock, login, shutdown, reboot
    SCREENSAVER=1   # overseer screensaver
    BAR_TABS=1      # STAT INV DATA MAP RADIO workspace tabs
    TAB_LABELS=STAT,INV,DATA,MAP,RADIO   # tab names, see below
    STATUS_STRIP=1  # rust line, trefoil menu button, Wasteland clock
    AURA=1          # tint the extras to match a zone wallpaper
    UPDATE_CHECK=1  # daily check for a newer Wasteland on GitHub

Then run `omarchy theme set wasteland` again to apply it.

### See them right now

No need to wait for a reboot or the idle timer:

    ~/.local/bin/wasteland-boot --force                                      # boot animation
    ~/.config/omarchy/themes/wasteland/extras/bin/wasteland-screensaver force  # screensaver
    omarchy-shell lock crtOn                                                 # CRT power-on

### Uninstall

    bash ~/.config/omarchy/themes/wasteland/extras/uninstall.sh

This brings back Omarchy's normal lock screen, idle service, workspaces, clock
and menu button. It also tucks the Wasteland plugins, hook and Hyprland file
into a backup folder and removes the `require` line. Add `--purge` if you want
your `features.conf` deleted too. After that, pick another theme or remove this
one with `omarchy theme remove wasteland`.

Be sure to remove the extras **before** the theme itself. The lock screen will
still work without it (it just falls back to the normal look), but the
add-on scripts live in the theme folder.

### Good to know

- The extras are built on copies of four Omarchy plugins (`omarchy.lock`,
  `omarchy.idle`, `omarchy.workspaces` and `omarchy.clock`), so a big Omarchy
  update could change how they behave. If anything looks off after an update,
  run `uninstall.sh` and please open an issue so I can fix it.
- If you already use a different workspace or clock add-on, Wasteland's version
  sits next to it instead of replacing it.
- `omarchy theme install` skips `.lua` files and terminal configs when it
  installs a theme from git. That's why the Hyprland rules come with the extras
  script, which you run yourself.

## Customize tab names

With the extras installed, your first five workspaces show up as STAT / INV /
DATA / MAP / RADIO. Prefer your own names? Here's how:

1. Open `~/.config/omarchy/wasteland/features.conf` (install.sh creates it).
2. Find (or add) the `TAB_LABELS` line and list your names, separated by
   commas. They're assigned to workspaces 1, 2, 3 and so on, up to 10:

       TAB_LABELS=CODE,WEB,CHAT,MUSIC,MAIL

   - Any workspace without a name just shows its number. To skip one, leave
     it blank, like `CODE,,CHAT`.
   - Extra spaces don't matter, and quotes are optional. Shorter names keep
     the bar tidy.
   - To go back to the defaults, leave it blank (`TAB_LABELS=`) or delete the
     line.

3. Apply it:

       omarchy theme set wasteland

   The bar updates within a second, with no restart needed.

If you'd rather have plain numbers, set `BAR_TABS=0` in the same file. The
lock screen keeps its STAT / INV / DATA / MAP / RADIO tabs either way.

## Files

    colors.toml, icons.theme, backgrounds/, preview.png   the theme
    extras/install.sh, extras/uninstall.sh                optional add-on
    extras/lib/common.sh, extras/VERSION                  shared paths and checks, extras version
    extras/plugins/wasteland.*                            shell plugins (QML)
    extras/bin/                                           boot animation, screensaver, lock check, updater, aura watch
    extras/auras.conf                                     zone wallpaper colours (auras)
    tools/make-zone-wallpapers.py                         draws backgrounds/zone-*.png
    extras/assets/                                        trefoil artwork (SVG, PNG, text)
    extras/hooks/, extras/hypr/                           theme-set hook, Hyprland rules
    extras/features.conf, extras/on-theme-set             feature switches
    images/                                               screenshots

## Credits

- The theme, wallpaper, radiation symbol artwork, and all the boot and
  screensaver text are original work by Matt Volz. The wallpaper was made from
  scratch with no third-party art or logos, and the radiation symbol is the
  standard hazard sign, drawn fresh for this theme.
- The extras plugins are modified copies of Omarchy's own shell plugins,
  © David Heinemeier Hansson, MIT licensed. See `NOTICE.md`.
- Vault Boy, Pip-Boy and PIP-OS are trademarks of Bethesda Softworks LLC
  (Fallout). The lock screen mascot
  (`extras/plugins/wasteland.lock/pipboy-mascot.png`) and the PIP-OS lock text
  are non-commercial fan art. They are not covered by this theme's MIT license.
  This theme is not affiliated with or endorsed by Bethesda or ZeniMax.
- Not affiliated with or endorsed by Omarchy.

## License

MIT. See `LICENSE`.
