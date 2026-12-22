# Keyboard-free ScummVM and djcmd on the PHJ00

## Hold Home for three seconds

With [X11](x11.md) and the optional profile installed, hold Home at the local login prompt on tty1, tty2 or tty3 to open ScummVM. In a game, the same gesture sends Ctrl+F5 once per hold. Release before repeating. Select Return to Launcher to switch games or quit ScummVM to return to the login prompt. Simulated presses on tty2 verified launch and return. A short press left the login screen in place.

Anyone with physical access can use this ScummVM profile and its saves. The account has separate settings and no login shell. Reserve tty8 for games. The helper checks for the same agetty process and skips launch when Xorg is active.

On Debian 12, install the X11 scripts first. Run once as root from the Surco repository root.

```sh
apt-get install python3 kbd procps libxtst6 scummvm
useradd --system -U -m -d /var/lib/surco-game -s /usr/sbin/nologin surco-game
install -d /srv/surco-games
install -Dm755 config/x11/login-game /usr/local/lib/surco/login-game
install -m644 config/x11/surco-*.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now surco-login-game.service
```

Place your games in /srv/surco-games with read access for surco-game. Add them from the launcher. The service makes this directory read-only. The test tablet used an existing library mounted read-only at that path. Saves live in /var/lib/surco-game/.local/share/scummvm/saves. To disable passwordless access, exit the game and run `systemctl disable --now surco-login-game.service`.

## Share the library and saves

Close ScummVM and run these commands as root from the repository root. Anyone with access to the button can change shared settings and overwrite saves. Use this optional mode only on a trusted tablet. The button session also receives the permissions of the `users` group.

```sh
apt-get install util-linux
install -m755 config/x11/scummvm /usr/local/bin/scummvm
install -d -o root -g users -m 2770 /var/lib/surco-scummvm /var/lib/surco-scummvm/saves
install -Dm644 config/x11/shared-library.conf /etc/systemd/system/surco-game.service.d/library.conf
systemctl daemon-reload
```

Check that `id -nG` lists `users` for your account. Open `surco x scummvm` and add games from `/srv/surco-games`. The button and members of that group use `/var/lib/surco-scummvm/scummvm.ini` and its sibling `saves` directory. Only one shared session can run at a time. Invoking `/usr/games/scummvm` directly bypasses the launcher.

Existing profiles stay in place. To migrate, back up both profiles and copy saves from each `~/.local/share/scummvm/saves` without overwriting occupied slots. Preserve game IDs when importing settings. Use paths readable by both sessions. We tested Maniac Mansion Deluxe in AGS with extracted data including all five numbered files.

## NetSurf

Install `netsurf-gtk`. Close the browser and run `python3 tools/setup-netsurf.py` as a regular user from the repository root. Search with DuckDuckGo Lite from the home page. We tested a query in NetSurf 3.10 on the PHJ00. The address bar may treat words as URLs. Existing files are backed up with a `.before-lite` suffix in the NetSurf configuration directory.

## Audio

Disabling DAC Companding on the PHJ00 with WM8903 and linear PCM resolved distortion in Full Throttle. This affects all playback. As root, check the setting and try the change. Use `alsactl store Ventana` only if you want to persist all current mixer levels.

```sh
amixer -c Ventana sget 'DAC Companding'
amixer -c Ventana sset 'DAC Companding' off
```

For MIDI games we tested FluidSynth with the fluid-soundfont-gm package, /usr/share/sounds/sf2/FluidR3_GM.sf2 and `midi_gain=100` in the active profile’s [scummvm] section. Close the application before editing. Full Throttle uses digital audio.

## djcmd

Tested on Debian 12 armhf for Cortex-A9 without NEON. From the project root, with git installed, run as a regular user with sudo access. The [build script](../../tools/build-djcmd.sh) links libatomic. The commands download [djcmd](https://github.com/djcmd-project/djcmd) separately.

```sh
sudo apt-get install gcc libc6-dev libasound2-dev libncurses-dev libsqlite3-dev
tool="$PWD/tools/build-djcmd.sh"
dir=$(mktemp -d)
git clone https://github.com/djcmd-project/djcmd.git "$dir/djcmd"
cd "$dir/djcmd"
git checkout --detach 0f8830a2d886450e81e07cd7b957d6ebe4a4856f
sh "$tool" && sudo install -m755 djcmd /usr/local/bin/djcmd
mkdir -p "$HOME/.config/djcmd" "$HOME/Music"
printf '%s\n' "$HOME/Music" > "$HOME/.config/djcmd/library"
```

The final line sets the initial library folder. Skip it to preserve an existing setting. Run `djcmd` from a console with ALSA access. Use j/k to browse, Enter to load, Space to play and Q to quit. Playback was verified with a temporary WAV through ALSA. Simultaneous mixing and MIDI controllers remain untested.
