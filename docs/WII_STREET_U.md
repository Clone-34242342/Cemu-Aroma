# Wii Street U Revival in Cemu Aroma

This guide covers the files used by the tested Wii Street U v144 startup. You need your own Wii Street U title dump and Wii U system dump, the [Wii Street U Revival release](https://github.com/Clone-34242342/WiiStreetU-Revival/releases), this fork of Cemu, and the **Cemu Aroma tested SD modules** ZIP from the emulator release. The emulator downloads contain no game, Nintendo system files, or Revival content.

## Find Cemu's folders

Start Cemu once, then use **File → Open Cemu folder** to open its user data directory. Use **File → Open MLC folder** to open the MLC directory selected for this profile. These menu items are more reliable than guessing a path:

| Setup | Typical Cemu user data directory |
| --- | --- |
| Windows | `%APPDATA%\Cemu` |
| Windows portable mode | The `portable` folder next to `Cemu.exe`, or the executable directory for an older portable configuration |
| Linux AppImage | `~/.local/share/Cemu`, unless `XDG_DATA_HOME` or portable mode changes it |

The `cafeLibs` and emulated `sdcard` directories below belong inside the **Cemu folder**. The system content packs belong inside the **MLC folder**. Do not put these files beside the AppImage or inside the Aroma ZIP.

## Copy system files from your own Wii U dump

The tested startup loaded these four RPLs. In the dump used for validation, they were under `mlc01/sys/title/00050010/1000400A/code/`. Other dumps may use another system title directory, so locate each by filename and use files from the same console dump.

| File from your Wii U dump | Destination in Cemu folder | Why it appeared in the test |
| --- | --- | --- |
| `snd_user.rpl` | `cafeLibs/snd_user.rpl` | Sound library |
| `nsyskbd.rpl` | `cafeLibs/nsyskbd.rpl` | Keyboard service |
| `swkbd.rpl` | `cafeLibs/swkbd.rpl` | Software keyboard |
| `erreula.rpl` | `cafeLibs/erreula.rpl` | Wii U dialog UI |

For the native keyboard and dialog RPLs, Cemu also checks for their content packs in the selected MLC. Preserve these paths from your dump if they are not already in that MLC:

- `sys/title/0005001b/1004f000/content/00/swkbd/swkbd.pack`
- `sys/title/0005001b/10051000/content/00/erreula/erreula.pack`

Cemu normally enables **Load shared libraries** for a game. If you changed that expert option in Wii Street U's game profile, turn it back on so Cemu reads `cafeLibs`.

## Install the Aroma modules and Revival plugin

1. With the title closed, open **Options → General settings → General**, enable **Aroma plugins**, and select **Open plugins folder**. It should be `sdcard/wiiu/environments/aroma/plugins` inside the Cemu folder.
2. Extract the **Cemu Aroma tested SD modules** ZIP into the Cemu folder. It creates `sdcard/wiiu/environments/aroma/modules/` with seven `.wms` files, including `KernelModule.wms` and `PluginBackend.wms`. Keep the archive's directory structure; do not place the WMS files in `plugins`.
3. Put `WiiStreetU-Direct.wps` from the latest Revival release in `sdcard/wiiu/environments/aroma/plugins/`. The WPS file is a plugin; it does not belong in `modules`.
4. Prepare the Revival title content using the [Revival release instructions](https://github.com/Clone-34242342/WiiStreetU-Revival/releases). Launch your own Wii Street U title dump in Cemu.

The included seven WMS images are the Aroma set tested with this fork. Another Aroma version or plugin may behave differently. For direct plugin debugging without the modules, the emulator also accepts `--aroma-plugin /path/to/WiiStreetU-Direct.wps`.

## Check the first boot

Open `log.txt` in the Cemu folder. In the tested run, Cemu logged all seven `WUMS: Linked ...` modules, reported that the guest WUPS backend owns plugin discovery, loaded the four RPLs from `/cafeLibs/`, then logged `Aroma content: mounted wsudata:/`. Those messages establish that the runtime, system libraries, and Revival plugin started. The map and panorama still depend on the separate Revival files and network services.

- `WUMS: ... requires module homebrew_kernel` means `KernelModule.wms` is absent or the module ZIP was extracted to the wrong folder.
- `WUMS: Aroma module linking stopped with ... missing requirements` means the modules did not link. Check that all seven WMS files are in `modules`.
- If Cemu does not log `/cafeLibs/` for the four RPLs, check the Cemu folder, the title's **Load shared libraries** option, and the two MLC pack paths above.
- If `wsudata:/` never mounts, check the Revival WPS path and the prepared Revival content. The emulator ZIP alone does not include them.
