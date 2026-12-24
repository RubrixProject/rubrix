# Rubrix developer preview · Windows x64

This developer preview ships unsigned Windows programs. Windows 11 with DX12 was tested. Do not bypass security warnings or install a runtime from an invitation. Verify the SHA-256 of your download against a trusted release. Extract the entire ZIP into a writable folder. Keep the programs and their companion files together. No administrator access, account or programming tools are needed.

## Play Tideball

In Complete, open Player first. Run **rubrix-launcher.exe**, choose **Add game**, select **Tideball-1.rbix**, compare the signer in VERSION.txt and choose **Install** and **Play**. Click to capture, Escape to release. Use WASD, mouse, Space to jump and Shift to dash. Hold E or left click near a ball to kick along your view. Right click lobs. Score in the opposite colour. White is worth one, gold two. First to seven or ahead at 90 seconds wins. Try to reach seven alone.

Choose **Host** and **Start server** to start a room. Send the invitation privately. Friends can inspect the invitation in **Local network**. Anyone who can reach the host may download the game and attempt to join. Use a trusted network. No relay or router configuration is included.

## Create and share

In Complete, open Studio first. Run **rubrix-studio.exe** and open the Examples/Tideball folder. Select a stripe in Explorer and change its colour. F5 tests the scene. F5 again returns. Wait for Saved and use File → Export game. Choose your own slug and creator name. Distribute the resulting .rbix and applicable notices. The supplied game module is inspectable. Changing Rust gameplay requires the source tools. No native game redistribution in this preview.

The first export generates an unencrypted private key under %LOCALAPPDATA%\Rubrix\Creator. Back it up privately outside the project. Never share it, the cache or your settings. Future releases need the same signing key and slug and a higher release number.

## Operator and developer tools

The Server ZIP uses **rubrix.exe** and its runtimes directory. In PowerShell, inspect first, then serve on loopback. Add --lan only for a trusted private network. Ctrl+C stops hosting.

    .\rubrix inspect .\Tideball-1.rbix
    .\rubrix serve .\Tideball-1.rbix --yes --seats 16 --quiet

The Studio ZIP includes kit, MCP over stdio, render, run-game, session and all preview helpers. Try `.\kit .\Examples\Tideball validate`. Keep the project directory writable.

## Update or remove

Unpack a trusted newer runtime into a new folder. Use Launcher Update for a newer game release. Old releases remain separately playable. Uninstall game versions in the library, then clear the cache. Remove optional file associations before moving the folder. Close all programs and delete the extracted folder only after copying out projects you want to keep. Player data under %LOCALAPPDATA%\Rubrix\Player is separate. Retain creator keys. Windows and GPU caches may persist.

Read Licences/README.md. There is no warranty. Physical LAN, accessibility and low-end GPUs still require testing. Use a trusted private network during the preview. The [release page](https://github.com/RubrixProject/rubrix/releases) includes corresponding source and checksums.


## Verify Tideball release 1

Compare the full signing fingerprint in Launcher. The game signature covers the content. The Windows executables are unsigned.

    66b6b1200a400e09f2600e7da3ec365e47fa47c3c0870d4403f0069d96efdc3b

SHA-256 of Tideball-1.rbix

    0126145e83367b20e72c96ebf1255777d495f4207d4561eca2c270e786e5925f
