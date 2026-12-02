# Pinball CTL

Pinball CTL helps you build and run your own homebrew pinball machine. A
Raspberry Pi runs the game software, while an ESP32-S3 reads switches, controls
supported outputs and enforces configured coil safety limits. Use your browser
to configure hardware, create game rules and scoring, and add lighting, sound
and backglass displays.

- [Website](https://www.pinballctl.com/)
- [Documentation](https://www.pinballctl.com/docs/)
- [Releases](https://github.com/pinballctl/pinballctl/releases)

![Pinball CTL Control Center with Modes in the Authoring menu](media/website/assets/img/tour-control-centre.webp)

## Quick start

For a cabinet or test bench, use a Raspberry Pi 5 with 64-bit Raspberry Pi OS.
Install a tagged release or run from a source checkout for development, then
open the web interface from a browser on the same network. You can get the
software running before connecting an ESP32-S3. For your first hardware test,
start with one switch and keep coil power disconnected.

For development and previewing gameplay, you can run Pinball CTL directly on
macOS. On Windows, you can use a browser to connect to a Pi or try running the
app locally in WSL 2 with Ubuntu. A Linux virtual machine is another
experimental option, and Docker requires a custom setup. See the
[Getting Started guide](https://www.pinballctl.com/docs/user-guide/getting-started/)
for prerequisites, installation commands and your first input test.

## Licence

See [LICENSE](LICENSE) for the Pinball CTL Community Licence and commercial-use terms.
