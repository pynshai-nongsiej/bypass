# Bypass utility (MT6785 only)
Standalone utility to disable MT6785 (`hw_code 0x813`) BootROM protection (SLA and DAA).

## Usage on Windows
Skip steps 1-5 after first usage

1. Install [python](https://www.python.org/downloads) (select "Add Python X.X to PATH")
2. Install [libusb-win32](https://sourceforge.net/projects/libusb-win32/files/libusb-win32-releases/1.2.6.0/libusb-win32-devel-filter-1.2.6.0.exe/download)
3. Launch filter wizard, click next
4. Connect powered off phone with volume+ button, you should see new serial device in the list. Select it and click install
5. Install pyusb and pyserial with command:
```
pip install pyusb pyserial
```
6. Run this command and connect your powered off phone with volume+ button, you should get "Protection disabled" at the end
```
python main.py
```
7. After that, without disconnecting phone, run SP Flash Tool


## Usage on Linux
Skip steps 1-2 after first usage
To use this you need [FireISO](https://github.com/amonet-kamakiri/fireiso/releases) or [this patch](https://github.com/amonet-kamakiri/kamakiri/blob/master/kernel.patch) for your kernel

Prebuilt kernels for various distros are available [here](https://github.com/amonet-kamakiri/prebuilt-kernels)

1. Install python
2. Install pyusb and pyserial as root with command:
```
pip install pyusb pyserial
```
3. Run this command as root and connect your powered off phone with volume+ button, you should get "Protection disabled" at the end
```
./main.py
```
4. After that, without disconnecting phone, run SP Flash Tool in UART Connection mode

## Credits
- [@chaosmaster](https://github.com/chaosmaster)
- [@xyzz](https://github.com/xyzz)


git clone https://github.com/bkerler/oppo_decrypt.git
cd oppo_decrypt
pip3 install pycryptodome docopt
python3 ofp_mtk_decrypt.py path/to/firmware.ofp extracted_rom/



That usb.core.NoBackendError: No backend available happens because libusb-win32 is not installed on that Windows PC yet, so pyusb has no USB backend DLL/filter to talk to the MediaTek port alongside COM3.

Fix on Windows
Download and install libusb-win32-devel-filter-1.2.6.0.exe: https://sourceforge.net/projects/libusb-win32/files/libusb-win32-releases/1.2.6.0/libusb-win32-devel-filter-1.2.6.0.exe/download (This installs libusb0.dll into Windows, which fixes NoBackendError.)
Install the device filter for your phone:
Open Filter Wizard (launched at the end of the installer, or from Start Menu → libusb-win32 → Filter Wizard).
Select Install a device filter → Next.
Power off the phone completely, hold Vol+ & Vol- (or Vol+), and plug it in.
Select the MediaTek USB device (VID_0E8D / PID_0003 / COM3) in the list and click Install.
Run main.py again:
Unplug the phone, hold Power 10–15s to make sure it is completely off.
Run python main.py in cmd.
Hold Vol+ & Vol- and plug the phone in—it should now finish with Protection disabled.
Flash with SP Flash Tool (Windows):
Do not unplug the phone after Protection disabled.
Open SP Flash Tool, load MT6785_Android_scatter.txt from the original extracted_rom (SP Flash Tool reads the sparse .img files directly—no raw_rom conversion needed), set Download Only (uncheck preloader unless needed), and click Download. (If SP Flash Tool doesn't detect it over USB, switch SP Flash Tool's connection to UART / COM3 in Options.)
