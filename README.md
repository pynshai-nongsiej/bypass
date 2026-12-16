# MT6785 Bypass & Realme Stock ROM Flashing Guide

Standalone MT6785 (`hw_code 0x813`) BootROM SLA/DAA bypass utility (`main.py`), Android sparse-to-raw converter (`unsparse.py`), and bundled `mtkclient` setup for flashing Realme MT6785 stock ROMs on Windows, macOS, and Linux.

---

## Method 1: `mtkclient` on Windows (Recommended)

`mtkclient` handles BootROM bypass and flashing directly without SP Flash Tool handoff hangs.

### 1. Driver Setup (Windows 10/11)
1. If you previously installed a `libusb-win32` filter for the MediaTek COM port, open **libusb-win32 Filter Wizard** → **Remove a device filter** and remove it so it does not conflict with UsbDk.
2. Install standard MediaTek VCOM/Serial drivers (or use the default Windows `COM` port driver with no warning icon in Device Manager).
3. Download and install **UsbDk (64-bit `.msi`)** from [daynix/UsbDk releases](https://github.com/daynix/UsbDk/releases/). Reboot Windows if prompted.

### 2. Install `mtkclient` Dependencies
Open `cmd.exe` inside this repository folder (`mtkclient` is already included):
```bat
cd mtkclient
pip install -r requirements.txt
```
*(If `pip` fails only on `fusepy`, you can ignore it—or install [WinFsp](https://winfsp.dev/rel/). Flashing does not require FUSE.)*

### 3. Extract `.ofp` Stock ROM (if your firmware is `.ofp`)
If your Realme firmware is an `.ofp` package, decrypt/extract it first using [oppo_decrypt](https://github.com/bkerler/oppo_decrypt):
```bat
git clone https://github.com/bkerler/oppo_decrypt.git
cd oppo_decrypt
pip install pycryptodome docopt
python ofp_mtk_decrypt.py path\to\firmware.ofp extracted_rom
```

### 4. Convert Android Sparse Images to Raw
`mtkclient` writes raw partition bytes, while Realme `.ofp` packages store `super.img`, `userdata.img`, `cache.img`, `my_custom.img`, and `opporeserve2.img` as Android sparse images (`0xED26FF3A`). Convert the ones you need to raw first:

```bat
python unsparse.py oppo_decrypt\extracted_rom\opporeserve2.img oppo_decrypt\raw_rom\opporeserve2.img
python unsparse.py oppo_decrypt\extracted_rom\my_custom.img oppo_decrypt\raw_rom\my_custom.img
python unsparse.py oppo_decrypt\extracted_rom\super.img oppo_decrypt\raw_rom\super.img
```
*(Make sure the destination folder `oppo_decrypt\raw_rom` exists first: `mkdir oppo_decrypt\raw_rom`.)*

### 5. Enter BROM Mode & Test Connection
> **Important:** Always **unplug the phone first**, hold **Power 10–15 seconds** to turn it completely off, start the `mtk.py` command **while unplugged**, and *then* hold **Volume+ and Volume-** while plugging the USB cable in.
> Also keep `--var1 0xa --preloader ...` **after** the subcommand (`printgpt`, `w`, `wo`, `e`)—putting flags before the subcommand causes `mtk.py`'s argument parser to ignore them.

```bat
cd mtkclient
set ROM=..\oppo_decrypt\extracted_rom
set RAW=..\oppo_decrypt\raw_rom

python mtk.py printgpt --var1 0xa --preloader "%ROM%\preloader_oppo6785.bin"
```
*(If default `kamakiri2` gives a USB permission error, append `--ptype kamakiri`.)*

### 6. Back Up Critical Calibration Partitions (Recommended)
```bat
python mtk.py r nvram,nvdata,nvcfg,proinfo,persist backup_nv --var1 0xa --preloader "%ROM%\preloader_oppo6785.bin"
```

### 7. Flash Stock ROM Partitions
*(Skips `preloader` for safety; skips flashing `cache.img`/`userdata.img` and wipes them instead.)*

1. Flash raw boot/modem/firmware partitions:
   ```bat
   python mtk.py w vbmeta,vbmeta_system,vbmeta_vendor,md1img,spmfw,audio_dsp,scp1,scp2,sspm_1,sspm_2,cam_vpu1,cam_vpu2,cam_vpu3,cdt_engineering,lk,lk2,boot,logo,dtbo,recovery,tee1,tee2 "%ROM%\vbmeta.img,%ROM%\vbmeta_system.img,%ROM%\vbmeta_vendor.img,%ROM%\md1img.img,%ROM%\spmfw.img,%ROM%\audio_dsp.img,%ROM%\scp.img,%ROM%\scp.img,%ROM%\sspm.img,%ROM%\sspm.img,%ROM%\cam_vpu1.img,%ROM%\cam_vpu2.img,%ROM%\cam_vpu3.img,%ROM%\cdt_engineering.img,%ROM%\lk.img,%ROM%\lk.img,%ROM%\boot.img,%ROM%\logo.bin,%ROM%\dtbo.img,%ROM%\recovery.img,%ROM%\tee.img,%ROM%\tee.img" --var1 0xa --preloader "%ROM%\preloader_oppo6785.bin"
   ```
2. Flash remaining system/vendor preload partitions:
   ```bat
   python mtk.py w special_preload,opporeserve2,my_custom "%ROM%\special_preload.img,%RAW%\opporeserve2.img,%RAW%\my_custom.img" --var1 0xa --preloader "%ROM%\preloader_oppo6785.bin"
   ```
3. Flash `super`:
   ```bat
   python mtk.py w super "%RAW%\super.img" --var1 0xa --preloader "%ROM%\preloader_oppo6785.bin"
   ```
4. Erase `cache` + `userdata` and reboot:
   ```bat
   python mtk.py e cache,userdata --var1 0xa --preloader "%ROM%\preloader_oppo6785.bin"
   python mtk.py reset
   ```

---

## Method 2: `mtkclient` on macOS

1. Install system libraries via Homebrew:
   ```sh
   brew install openssl libusb
   ```
2. Install Python packages globally (no virtualenv required):
   ```sh
   cd mtkclient
   pip3 install --pre --no-binary capstone capstone
   pip3 install PySide6 libusb
   pip3 install -r requirements.txt
   ```
3. Use **`mtk.py` CLI** (not `mtk_gui.py`, which has a UI check bug showing `"Error initialising. Did you install the drivers?"`) and always pass **`--ptype kamakiri`** (because macOS's `AppleUSBCDC` driver blocks `kamakiri2`'s interface-0 control transfer with `[Errno 13] Access denied`):
   ```sh
   python3 mtk.py printgpt --ptype kamakiri --var1 0xa --preloader ../oppo_decrypt/extracted_rom/preloader_oppo6785.bin
   ```
4. For large writes like `super.img` on macOS, prefix the command with `caffeinate -i` so macOS doesn't sleep/suspend USB mid-transfer, and connect directly to a Mac USB port (no hub).

---

## Method 3: Standalone `main.py` Bypass + SP Flash Tool (Windows / Linux)

`main.py` disables MT6785 (`0x813`) BootROM SLA/DAA protection so SP Flash Tool can connect.

### Windows Setup
1. Install [Python 3](https://www.python.org/downloads) (check **Add Python to PATH**).
2. Install [libusb-win32](https://sourceforge.net/projects/libusb-win32/files/libusb-win32-releases/1.2.6.0/libusb-win32-devel-filter-1.2.6.0.exe/download) (installs `libusb0.dll` needed by `pyusb`, preventing `usb.core.NoBackendError: No backend available`).
3. Launch **Filter Wizard** → **Install a device filter** → connect powered-off phone with **Vol+ & Vol-** → select the MediaTek USB device (`VID_0E8D&PID_0003`) → **Install**.
4. Install Python dependencies:
   ```bat
   pip install pyusb pyserial
   ```
5. Run bypass, then plug in the powered-off phone holding **Vol+ & Vol-**:
   ```bat
   python main.py
   ```
6. Once it prints `Protection disabled`, **do not unplug**—open **SP Flash Tool**:
   - Use **`MTK_AllInOne_DA.bin`** from SP Flash Tool's own folder as the Download Agent.
   - Load `MT6785_Android_scatter.txt` from `extracted_rom` (SP Flash Tool handles sparse `.img` files natively).
   - Uncheck `preloader` unless recovering a damaged preloader.
   - If SP Flash Tool stalls at `Download DA 100%`, check **Options → Connection** (try **USB Full Speed** on a USB 2.0 port, or **UART** on the detected COM port at `921600`/`115200`) and ensure the **MediaTek USB VCOM Driver** is installed.

### Linux Setup
Requires [FireISO](https://github.com/amonet-kamakiri/fireiso/releases) or [this kernel patch](https://github.com/amonet-kamakiri/kamakiri/blob/master/kernel.patch) ([prebuilt kernels](https://github.com/amonet-kamakiri/prebuilt-kernels)):
```sh
sudo pip install pyusb pyserial
sudo python3 main.py
```
After `Protection disabled`, leave the phone connected and run SP Flash Tool in **UART** connection mode.

---

### `main.py` CLI Options
- `-s, --serial_port`: Connect to an existing serial port
- `-f, --force`: Force exploit even if SLA and DAA are disabled
- `-n, --no_handshake`: Skip initial BootROM handshake
- `-m, --crash_method {0,1,2}`: Preloader crash method (default `0`)

## Credits
- [@chaosmaster](https://github.com/chaosmaster)
- [@xyzz](https://github.com/xyzz)
- [@bkerler](https://github.com/bkerler) (`mtkclient` / `oppo_decrypt`)
