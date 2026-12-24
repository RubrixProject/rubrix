# Rubrix 0.1.0-preview.1 · Windows x64

Try a round of Tideball, edit its stadium or host an independent room.

![A Tideball match](https://raw.githubusercontent.com/RubrixProject/rubrix/v0.1.0-preview.1/handbook/media/tideball.png)

These early binaries are unsigned. Use trusted downloads and check SHA256SUMS before extracting. Choose **Player** for Launcher and the game, **Studio** for the editable project and creator tools, **Complete** for both or **Server** for an independent host. Keep each folder together in a writable location. No Git, Python or Rust needed to play or edit the level.

If downloading or redistributing the separate game file, keep Tideball-1-NOTICES.txt beside it. Start rubrix-launcher.exe and add Tideball-1.rbix. In Studio open Examples/Tideball and try F5. See START-HERE.md for controls, hosting, updates and removal. Windows 11 x64 with DX12 is the reference platform. The preview has no internet relay or Linux process sandbox. Interfaces are experimental. Runtime line 1, game interface 0.4, network and package format 0.

Each component’s corresponding source ZIP is attached. Check SOURCES.txt and extract under one parent. For the integrated Git workflow clone the rubrix tag into a directory named workspace and follow the [build guide](https://github.com/RubrixProject/rubrix/blob/v0.1.0-preview.1/handbook/engineering/develop.md). Engine, Studio and Launcher are AGPL-3.0-only. See the included notices for all terms. No native game redistribution in this preview.


## Verify Tideball release 1

Compare the full signing fingerprint in Launcher. The game signature covers the content. The Windows executables are unsigned.

    66b6b1200a400e09f2600e7da3ec365e47fa47c3c0870d4403f0069d96efdc3b

SHA-256 of Tideball-1.rbix

    0126145e83367b20e72c96ebf1255777d495f4207d4561eca2c270e786e5925f
