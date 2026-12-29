# RGBs-control-open-rgb

RGB control for the wired SteelSeries Prime Mini (`1038:184d`) with
[OpenRGB](https://gitlab.com/CalcProgrammer1/OpenRGB). Protocol as documented by
[rivalcfg](https://github.com/flozz/rivalcfg).

There are two ways to use it:

- **Bridge script** (`prime_mini_bridge.py`): works alongside an installed OpenRGB.
- **Patch** (`openrgb-prime-mini.patch`): adds the mouse to OpenRGB itself.

**Status:** the bridge script has been tested on a real Prime Mini (rainbow mode).
The patch has not been tested on a real mouse yet.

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

## Patch

Made against OpenRGB commit `be4e3c0`. Adds a "Direct" color mode and save to mouse.
It builds with Qt 5 on Ubuntu.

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

## License

GPL-2.0-or-later, the same as OpenRGB.
