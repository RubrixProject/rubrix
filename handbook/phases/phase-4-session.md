# Playing Rubrix together

**Quick start on the reference PC.** Double-click `build\phase4\start.cmd`. This is a local copy of the measured programs, game and launch settings. It opens one window with sound, three other players and a ten-minute limit. Close the window or press Alt+F4 to stop. Escape releases the pointer. The offscreen recording and screenshots are beside the launcher.

To rebuild instead, run `.\dev serve playground --play --players 3` in the project folder. This opens a window and starts a local authority and three automated players. They walk, run, jump and throw. Your client connects to the same address as theirs. Close your window to end this session.

Use WASD, Shift, Space and E to move, run, jump and pick up or release objects. Click to capture, left click to throw, right click for first person, Escape to release. Press 2 to ask for a different jacket colour. Only player 1 can restart with 1.

For a separate headless server run `.\dev serve playground`. Copy the complete invitation from its output into `.\dev play playground --join "IP:port#fingerprint"` in another terminal. Repeat to add another player. With `--rooms 2` on the server use `--room 2` on clients to enter the other room. Stop the server with Ctrl+C.

For LAN use `--listen YOUR-LAN-IP:41000` on the host. A firewall prompt may appear. Share the printed invitation over a trusted channel. Everyone builds the same module locally and uses matching scenery, arguments and seed. Anyone who can reach the server and has the game can try to join. Use a trusted network. No accounts, discovery or downloads are required.

**Manual checks still open.** Try Alt+Tab between two windows while walking. Both should release the pointer and keys when losing focus. A click should capture only in the foreground window, Escape should always release it. Compare other players, held objects, throws, jumps and colours on two physical computers. The full [earlier checklist](phase-3-session.md) remains open.
