# Process lifecycle

Pinball CTL runs Gunicorn, the serial bridge and the Godot media supervisor as independent processes. Each can need maintenance while the other two keep running. A stopped media supervisor can prevent a scene from opening even while the webapp and bridge are available.

The CLI uses the same `<component> <action>` syntax for `all`, `webapp`, `bridge` and `godot`. A Godot-only command would address media recovery, but the common syntax also makes web and bridge maintenance discoverable through `pinballctl --help`. Existing startup commands and bare `pinballctl bridge` remain supported for scripts and the bridge unit.

Manual Godot startup checks the daemon socket. On installations with systemd units, the CLI delegates to systemd so those units retain ownership of the processes and their settings. In manual mode there is no automatic restart after a process exits.

Local validation exercised real Gunicorn and Godot supervisor lifecycle commands with a separate instance and no connected controller. Automated tests cover component routing, compatibility and systemd dispatch. Cabinet validation can check independent restarts on a systemd installation during maintenance. [Command reference](../developer-guide/development.md#run-the-application)
