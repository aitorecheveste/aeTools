# aeAtmos v1.0

aeAtmos is a Nuke tool for simulating and rendering dry ice, ground fog, haze and smoke.

## Installation layout

A new installation uses `~/.nuke/Aitor_Echeveste/Atmos`. The installer places Atmos inside the existing aeTools installation if present, including the older `~/.nuke/AitorEcheveste/aeTools/Atmos` layout. It adds the registration to the existing startup files and keeps the other gizmos and menu entries.

Upon restarting Nuke, the node appears under **Nodes → Aitor Echeveste → aeAtmos**. To remove the tool and its Python runtime, delete the installed `Atmos` folder and restart Nuke. The suite's startup scripts skip a missing tool folder.

## Package layout

| Path | Contents |
| --- | --- |
| `nuke/` | Node builder, Nuke callbacks and the generated noise atlas under `resources/` |
| `blink/` | Volume rendering kernels |
| `src/` and `presets/` | Simulator and artist presets |
| `.runtime/` | Private Python 3.11 installation, virtual environment and installation cache |

The suite's `init.py` adds the Atmos Nuke plug-in path separately from the recursive scan for the other tools. This keeps the simulator's Python packages out of Nuke's plug-in search.

This branch stages the Nuke integration for v1.0. The simulator payload and runtime bootstrap still need to be packaged and tested. The menu item is enabled once the node builder and noise atlas are present.
