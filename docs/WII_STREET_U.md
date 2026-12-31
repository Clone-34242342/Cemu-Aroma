# Wii Street U Revival in Cemu Aroma

Use your own Wii Street U title dump, a Cemu profile containing the system libraries dumped from your Wii U, and the [Wii Street U Revival release](https://github.com/Clone-34242342/WiiStreetU-Revival/releases). The emulator downloads contain no Wii U title or Nintendo system files. A profile missing the required system libraries will not boot this title reliably. The tested startup loaded `snd_user.rpl`, `nsyskbd.rpl`, `swkbd.rpl`, and `erreula.rpl` from Cemu's `cafeLibs` directory. Supply these from your own Wii U dump.

1. Download this fork's Windows package or Linux AppImage. Download the separate **Aroma SD modules** ZIP from the same release.
2. Start Cemu once. With the title closed, open **Options → General settings → General**, enable **Aroma plugins**, and select **Open plugins folder**. That opens `sdcard/wiiu/environments/aroma/plugins` in Cemu's user data directory.
3. Extract the Aroma ZIP into the user data directory so its `sdcard/wiiu/environments/aroma/modules/*.wms` files land beside that `plugins` directory. Put the Revival `WiiStreetU-Direct.wps` in `plugins`.
4. Prepare the Revival content using its release instructions and launch your own Wii Street U title. The plugin should appear in Cemu's log and mount `wsudata:/` before the map and panorama requests begin.

The seven bundled modules are the tested Aroma set. Other Aroma versions or plugins may behave differently. `--aroma-plugin /path/to/WiiStreetU-Direct.wps` remains available for direct debugging without the module set. Plugin and overlay files come from the separate Revival release, not from the emulator download.
