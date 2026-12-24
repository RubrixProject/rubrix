# Phase 3: the session with a person

**Partial feedback.** The player briefly tried the build and described the overall experience as excellent. Window focus and mouse capture sometimes seemed wrong. No individual check below was reported complete. Criterion 1 stays open.

Automated tests never take the keyboard, the mouse, the screen or the speakers. So these things need a person once, for about eight minutes. They decide whether a window inside our sandbox can do what a game needs (criterion 1 of [phase 3](phase-3.md), decision D-0006).

**Start, from the project folder, whenever it suits you:**

    build\session\start.cmd

This is a finished copy, so it works while somebody changes the source. It does the same as `dev play playground --ticks 36000 --report build/session/report.txt`.

A window with a figure on a course of stairs and boxes opens and takes the focus. **There is sound:** steps, coins, things that fall. It closes by itself after ten minutes, and at any time with its close button or Alt+F4. **Escape always gives the mouse back.** Nothing on your computer is changed. The program writes down what happened in `build/session/report.txt`: times, sizes, focus, buttons. No text that you type anywhere.

| Step | Do this | It works if |
|---|---|---|
| 1 | Only look while it starts | The window comes to the front by itself. Does it flash white or black? |
| 2 | Hold W, then A, S, D. Space jumps, Shift runs | The figure walks, without a click before |
| 3 | Click into the window and turn the mouse, several times around to one side | The pointer is gone, the view turns evenly and never stops at an edge |
| 4 | Hold W, press the left button some times | The figure throws balls in the direction of view |
| 5 | Press the right button, look around, press it again | The view goes into the head of the figure and back |
| 6 | Press Escape | The pointer is back and can leave the window |
| 7 | Click into the window, hold W, press Alt+Tab, release both | Another program is in front, the pointer is free, and the figure has stopped |
| 8 | Come back with a click on the title. Drag an edge, then maximise and restore | The picture follows, without stripes that stay |
| 9 | Minimise it, wait some seconds, open it again from the taskbar | The game went on, and the picture is there at once |
| 10 | Press F11, click, turn the mouse, press Alt+Tab, come back, press F11 again | It fills the monitor, and later has its old size and place |
| 11 | Listen: walk, jump from something, throw a ball far away and one at your feet. Turn while something rolls | Steps while walking, a thud when landing. Far is quieter than near, and the side is right |
| 12 | Only if you have a second device for sound, such as headphones: choose it in Windows while the game runs, then unplug it | Sound changes to the other device within a few seconds, twice. The game does not stop |
| 13 | Only if you have a second monitor: drag it there, press F11 twice | The same there |
| 14 | Only if you have a gamepad: both sticks, A, right trigger | Walking, looking, jumping, throwing |
| 15 | In the Task Manager, end the process `player.exe` | Within two seconds a new window is at the same place, and the game goes on. Does it have the focus? |
| 16 | If you like: collect all coins | A line says how long it took |
| 17 | Click its close button | The window closes, and the terminal says how many pictures there were |

Afterwards say which numbers did not work, or felt wrong. Everything else is in the report.
