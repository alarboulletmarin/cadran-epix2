# Cadran

An analog watch face for the Garmin epix (Gen 2), drawn for its 416 x 416 AMOLED screen.

![Cadran on a sports watch](docs/hero.jpg)

<sub>3D render made in Blender on a generic watch model, not a photo of an epix.</sub>

![Morning, rain, night with a low battery, and always-on mode](docs/simulator.png)

<sub>Captured in the Garmin simulator with sample values. From left to right: day, rain, night with a low battery, always-on.</sub>

- **Time**: hour, minute and second hands on a Roman numeral dial.
- **Sun**: a red dot travels along the arc from sunrise to sunset. At night it turns white and runs from sunset to sunrise.
- **Weather**: current conditions and temperature.
- **Today**: steps, distance (walking and running), floors climbed.
- **Heart rate** and **battery**, which turns red below 20 %.
- **Always-on mode**: outlined hands and twelve markers, with at most 0.7 % of the pixels lit.

The text on the watch face is in French.

## Supported watches

| Watch | `DEVICE` | Status |
| --- | --- | --- |
| epix (Gen 2) | `epix2` (default) | installed on a real watch |
| epix Pro (Gen 2) 47 mm | `epix2pro47mm` | builds, not tested on a watch |

## Install

For the epix (Gen 2), download `cadran.prg` from the [latest release](https://github.com/alarboulletmarin/cadran-epix2/releases/latest), then go straight to [Copy to the watch](#copy-to-the-watch). For the epix Pro, or to change the watch face, build it yourself.

### Build it yourself

#### 1. Set up the tools (once)

You need Java, `make`, OpenSSL and a free Garmin account.

Get [connect-iq-sdk-manager](https://github.com/lindell/connect-iq-sdk-manager-cli) from its [releases page](https://github.com/lindell/connect-iq-sdk-manager-cli/releases) and put the binary somewhere on your `PATH`. On 64-bit Linux:

```bash
curl -LO https://github.com/lindell/connect-iq-sdk-manager-cli/releases/download/v0.8.4/connect-iq-sdk-manager-cli_0.8.4_Linux_x86_64.tar.gz
tar -xzf connect-iq-sdk-manager-cli_0.8.4_Linux_x86_64.tar.gz connect-iq-sdk-manager
install -Dm755 connect-iq-sdk-manager ~/.local/bin/connect-iq-sdk-manager
```

Then, from this repository, download the SDK and the watch profiles:

```bash
connect-iq-sdk-manager agreement view      # read Garmin's licence
connect-iq-sdk-manager agreement accept
connect-iq-sdk-manager login               # prints a local address: open it to sign in
connect-iq-sdk-manager sdk set '^8'
connect-iq-sdk-manager device download --manifest=manifest.xml --include-fonts
```

#### 2. Build

```bash
make build                         # epix (Gen 2)
make build DEVICE=epix2pro47mm     # epix Pro 47 mm
```

This creates `bin/cadran.prg`. The first build also creates a signing key in `~/.connectiq/`. Back that key up: Garmin asks for the same one to publish updates of an app.

### Copy to the watch

Plug the watch in over USB and copy `cadran.prg` (in `bin/` if you built it) into its `GARMIN/Apps` folder, with your file manager or from a terminal.

On Linux with GVfs (GNOME and others):

```bash
gio copy bin/cadran.prg /run/user/$UID/gvfs/mtp:host=091e_*/"Internal Storage"/GARMIN/Apps/cadran.prg
```

On WSL2, copy it from Windows Explorer.

### Select it

1. Unplug the watch. It installs the watch face at that point, and the file disappears from `GARMIN/Apps`: that is expected.
2. Hold **UP/MENU** (middle left button) and open **Watch Face**.
3. Scroll to **Cadran** and apply it.

To update, copy the new `cadran.prg` the same way.

## Good to know

- Weather comes from the phone through Garmin Connect. After 3 hours without an update, the watch face shows `--` and no icon.
- The positioning permission is only used to work out sunrise and sunset. Without a position, they default to 7:30 and 18:30.
- In always-on mode, every other row of pixels is off, and the rows swap each minute to protect the AMOLED panel.
- The always-on display uses noticeably more battery than waking the screen with a wrist gesture.

## Development

| Command | |
| --- | --- |
| `make build` | compile `bin/cadran.prg` |
| `make release` | same, without debug information (which includes local file paths) |
| `make sim` | open the Garmin simulator |
| `make run` | build and load the watch face in the simulator |
| `make assets` | redraw the dial, icons and fonts, then the preview below (needs Pillow, numpy and cairocffi) |
| `make hero` | render the first image of this page (needs Blender, ImageMagick and the packages above) |
| `make package` | build `bin/cadran.iq` for a private beta on the Connect IQ store |

| File | |
| --- | --- |
| `source/CadranView.mc` | layout and drawing |
| `source/Sky.mc` | weather, sunrise and sunset |
| `source/Stats.mc` | steps, distance, floors, heart rate |
| `tools/gen_assets.py` | generates the dial, icons and bitmap fonts |
| `tools/preview.py` | draws the preview and checks the always-on limits |

The fonts are bitmaps that hold only the characters listed at the end of `tools/gen_assets.py`. If you add text with a new character, add it there and run `make assets`.

`tools/preview.py` draws the watch face without the SDK. It repeats the coordinates of `CadranView.mc`, so change both together.

![Preview drawn by tools/preview.py](docs/preview.png)

### Simulator on recent Linux distributions

The simulator in SDK 8.4.1 is linked against `webkit2gtk-4.0` and `libsoup-2.4`, which Arch and other recent distributions no longer ship, so `make sim` may fail to start. Building and installing on the watch do not need it.

## License

[MIT](LICENSE), except the typeface: [Jost](https://indestructibletype.com/Jost.html), under the SIL Open Font License ([`fonts-src/OFL.txt`](fonts-src/OFL.txt)).

This project is not affiliated with Garmin.
