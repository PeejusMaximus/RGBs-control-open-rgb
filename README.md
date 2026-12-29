# RGBs-control-open-rgb

RGB control for the wired SteelSeries Prime Mini (`1038:184d`) with
[OpenRGB](https://gitlab.com/CalcProgrammer1/OpenRGB). Protocol as documented by
[rivalcfg](https://github.com/flozz/rivalcfg).

There are two ways to use it:

- **Bridge script** (`prime_mini_bridge.py`): works alongside an installed OpenRGB.
- **Patch** (`openrgb-prime-mini.patch`): adds the mouse to OpenRGB itself.

**Status:** both paths have been tested on a real Prime Mini (2026-12-29): the
bridge in follow and rainbow modes, and the patch, which builds against OpenRGB
1.1+ and whose driver detects the mouse and sets colors. The patch's
save-to-mouse command is still untested.

## Bridge script

Needs Linux and Python 3.

Allow your user to write to the mouse (once):

```bash
echo 'KERNEL=="hidraw*", ATTRS{idVendor}=="1038", ATTRS{idProduct}=="184d", TAG+="uaccess"' | sudo tee /etc/udev/rules.d/60-prime-mini.rules
sudo udevadm control --reload-rules && sudo udevadm trigger
```

### Follow OpenRGB

```bash
python3 prime_mini_bridge.py
```

In OpenRGB, go to Settings, then E1.31 Devices, and add a device with IP `127.0.0.1`,
1 LED, start universe 1 and start channel 1. Save and rescan.

### Rainbow

```bash
python3 prime_mini_bridge.py --rainbow              # 5 seconds per cycle
python3 prime_mini_bridge.py --rainbow --period 10  # slower
```

Rainbow mode ignores OpenRGB. Stop any other copy of the script first, or the two
will fight over the color.

### Dry run and tests

```bash
python3 prime_mini_bridge.py --dry-run              # print colors, write nothing
python3 -m unittest -v                              # hardware-free unit tests
```

## Patch

Made against OpenRGB commit `be4e3c0` (2026-12-26, OpenRGB 1.1+). Adds a "Direct"
color mode and save to mouse. Builds with `qmake6` (Qt 6; verified with Qt 6.12.1).

### Build

```bash
git clone https://github.com/PeejusMaximus/RGBs-control-open-rgb.git
git clone https://gitlab.com/CalcProgrammer1/OpenRGB.git
cd OpenRGB
git apply ../RGBs-control-open-rgb/openrgb-prime-mini.patch
mkdir build && cd build
qmake6 ../OpenRGB.pro
make -j$(nproc)
```

### USB permissions and test

This replaces any manually installed `60-openrgb.rules`.

```bash
sudo ./openrgb --generate-udev-rules /etc/udev/rules.d/60-openrgb.rules
sudo udevadm control --reload-rules && sudo udevadm trigger
./openrgb --noautoconnect -d "Prime Mini" -c FF0000
```

`-d` matches by substring, so "Prime Mini" also matches an E1.31 device saved
under that name; use "SteelSeries Prime Mini" to target the patched driver.

## Troubleshooting

- **Bridge says "Prime Mini not found"**: the mouse is unplugged or the udev rule
  is missing. Check `lsusb` for `1038:184d` and re-run the rule commands above.
- **Port 5568 already in use**: another bridge instance or other E1.31 software
  has the port. Run only one bridge.
- **Nothing changes in follow mode**: check the OpenRGB E1.31 device is `127.0.0.1`,
  universe 1, 1 LED, start channel 1 — the bridge reads only the first three channels.

## License

GPL-2.0-or-later, the same as OpenRGB. See `LICENSE`.
