# Applying NOXcraft updates on Falix

The address `noxcraft27.falix.gg` is the player connection address. It does not grant file-manager or console access.

## Before changing anything
1. Open the Falix panel and select the NOXcraft server.
2. Stop the server completely.
3. Create/download a backup of the world folders and the `plugins` folder.
4. Confirm the server software is Paper 1.21.1 and Java 21. Do not upload Paper plugins to a Vanilla/Forge/Fabric server.

## Uploading the custom NOXcraftCore plugin
1. Open File Manager.
2. Open `plugins/`.
3. Upload the built `noxcraft-core-1.1.0.jar` file there.
4. If an older NOXcraftCore JAR exists, keep a backup outside `plugins/` and make sure only one active NOXcraftCore JAR remains.
5. Do not upload Maven source folders or the project ZIP; the server loads the JAR.

## Uploading third-party plugins
1. Upload each verified plugin's own `.jar` file directly into `plugins/`.
2. Do not upload the ZIP that contains the JARs.
3. Do not upload all 40 catalogue entries in one go. Use the install order in `PLUGIN-BY-PLUGIN-AUDIT.md`.
4. Start the server and inspect the console before adding the next group.
5. In console, run `plugins` and confirm each expected plugin is green. Red entries or startup exceptions mean it is not working.

## Important current status
The automated download run successfully downloaded 10 of the 16 essential catalogue entries. It skipped AuthMe Reloaded, EssentialsX, Vault, TAB, Floodgate, and spark because the Modrinth-only downloader did not find a matching release. This is a downloader-source/metadata limitation, not proof those plugins do not exist. Use the official project pages and confirm the exact Paper 1.21.1 build before upload.

## Do not launch publicly yet
The combined cracked-Java + AuthMe + Geyser/Floodgate design has an authentication compatibility warning. Resolve it first. Also confirm Falix assigned a reachable UDP port for Geyser; the Java hostname alone does not confirm UDP support.

## What to send for a live installation check
After the first controlled startup, share:
- a screenshot or copied text of the Falix Console startup log (hide tokens, passwords, private keys and account details);
- the output of `plugins`;
- the Paper version shown by `/version`;
- the allocated Geyser UDP port, if Falix provides one.

Never share your Falix password, SFTP password, RCON password, Floodgate `key.pem`, AuthMe passwords, or bot tokens.
