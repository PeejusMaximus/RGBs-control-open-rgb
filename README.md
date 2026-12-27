# RGBs-control-open-rgb

OpenRGB support for the wired SteelSeries Prime Mini (`1038:184d`), as a patch against
[OpenRGB](https://gitlab.com/CalcProgrammer1/OpenRGB) (made at commit `be4e3c0`).

Adds a "Direct" color mode and save to mouse. Protocol as documented by
[rivalcfg](https://github.com/flozz/rivalcfg).

**Status:** builds with Qt 5 on Ubuntu. Not yet tested on a real mouse.

## Build

```bash
git clone https://github.com/PeejusMaximus/RGBs-control-open-rgb.git
git clone https://gitlab.com/CalcProgrammer1/OpenRGB.git
cd OpenRGB
git apply ../RGBs-control-open-rgb/openrgb-prime-mini.patch
mkdir build && cd build
qmake6 ../OpenRGB.pro
make -j$(nproc)
```

## USB permissions and test

This replaces any manually installed `60-openrgb.rules`.

```bash
sudo ./openrgb --generate-udev-rules /etc/udev/rules.d/60-openrgb.rules
sudo udevadm control --reload-rules && sudo udevadm trigger
./openrgb --noautoconnect -d "Prime Mini" -c FF0000
```

## License

GPL-2.0-or-later, the same as OpenRGB.
