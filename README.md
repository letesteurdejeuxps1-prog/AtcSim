# ATC Sim

Click an aircraft or its label to select it and open its details. Click a shaded
value to edit it, then press Enter to apply or Esc to cancel. Requested heading,
altitude, IAS, vertical speed, and turn rate, along with squawk and route, can be
changed from the aircraft window.

The **Dots** button toggles aircraft radar-history trails. Aircraft levels are
shown in feet and as flight levels at or above the fixed transition level
(FL055). **Aircraft** and **Meteo** open their respective information windows.
The **Aircraft** and **CMD** menu buttons toggle their windows; selecting an
aircraft updates the Aircraft window only if it is already open.
The **INFO** button opens a compact, read-only window for the selected aircraft,
showing the aircraft whose label was most recently hovered:
`{Callsign} | Type {Type} | WTC/{wake} | SSR/{squawk}` and `Route: {route}`.
The **BRIGHT** button opens a keypad; entering four digits adds that squawk to
the highlight list. Click a listed squawk to remove it, or use **SELECT** and click
an aircraft or label to toggle that aircraft's highlight. Highlighted labels
are bright white; special squawk alerts retain their alert color.

Use **QDM** to draw a bearing and distance between two clicked positions,
airspace points, or aircraft. The preview follows the cursor after the first
click; right-click cancels it or removes a completed line. **0.5** sets aircraft
PRLs to 30 seconds.
Middle-click an aircraft label to toggle its route lines between the aircraft
and each remaining route point. A simulation clock starts at 09:00 and displays
the estimated crossing time beside each route point, based on the
aircraft's current ground speed.

In the aircraft window, enter requested altitudes as hundreds of feet (for
example, `25` means 2,500 ft and `110` means FL110). NAV follows the listed
route using airspace point names or abbreviations; HDG follows the requested
heading, and APP currently maintains the heading.

Resize the game window normally, or press **F11** to toggle borderless
windowed-fullscreen mode and restore the previous window size.

The **FIX** button beside requested vertical speed enables that requested rate;
when off, aircraft use the default climb/descent rate and the requested rate is
omitted from the radar label.

Open the **CMD** window to issue chained commands to the selected aircraft:
`→060`, `←120`, `↓200`, `↓20`, `↑240`, `*330`, `*ANDIE`, `/250`, and
`→060,6` / `↓80,20`. Separate commands with spaces. Click the input line to
place the cursor; Enter executes the command string. The numpad 8/2/4/6 keys
insert up/down/left/right arrows. Heading commands select HDG, while direct-to
point commands select NAV. Pressing Enter ends input focus. Turn-rate values in
the aircraft window are shown in degrees per minute; command turn rates use the
same unit. Selecting an aircraft while CMD is open clears and focuses the
command input for the next instruction.

Conditional clearances can be entered in CMD with `@L100 *360` (at FL100),
`@ANDIE /250` (at route point ANDIE), or `@T0925 => *180` (at 09:25).
Numpad 5 inserts `@`; pressing it again cycles through the selected aircraft's
route points. The **COND** window lists pending and executed clearances for the
selected aircraft; use the mouse wheel to browse longer lists.
