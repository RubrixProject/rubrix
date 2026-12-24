# Try a distribution with two people

Use two Windows PCs on a trusted private network and the same reviewed player folder. A human must approve any firewall or file association changes. Do not copy your profile, source project, signing key or caches.

1. In Studio open a copy of Sunbell Quay. Choose File → Export game. Give the release a creator name. Keep the private key on this PC. Choose Show exports.
2. On A open Rubrix Launcher and drop the .rbix file. Verify the creator fingerprint, install and play. Move the package away, restart Launcher with the internet disconnected, then play again. Check mouse capture, Alt+Tab, sound, text size, keyboard and closing the game.
3. On A choose Host, two rooms and four seats. Start server and join room two. Close just the game, confirm the authority stays up, then join again.
4. Give B just the trusted player folder. On B open Local network, refresh and inspect A. Check the game, author, size and invitation. Decline once. The library should remain empty. Accept and join room two. Both people check walking, jumping, remote movement and reconnect. Repeat with the copied invitation and verify zero game bytes on the second visit.
5. Interrupt a fresh transfer, re-open the link, then stop the host. Check the error and recovery with a new link. Try the console-only operator flow in `launcher/README.md`. Record adapter, Windows version, firewall prompts and anything unexpected without saving private addresses.
6. Install the next version. Start each, remove one and try the other. Try a damaged copy, a missing runtime and recovery. If desired, test the optional file association on a disposable account, then remove it. Confirm existing Windows choices stayed intact.

Record the results separately from [the automated report](phase-7.md#result). Earlier [input](phase-3-session.md), [network](phase-4-session.md) and [Studio](phase-6-session.md) sessions are still open.
