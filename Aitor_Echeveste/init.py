# python
import os
# nuke
import nuke



dirname = os.path.dirname(os.path.abspath(__file__))
nuke.pluginAddPath(os.path.join(dirname, 'Aitor_Echeveste'))



dirname, filename = os.path.split(os.path.abspath(__file__))

for root, dirs, files in os.walk(dirname):
    if 'Atmos' in dirs:
        dirs.remove('Atmos')
    nuke.pluginAddPath(root)


# BEGIN aeAtmos integration
import os
import nuke

_atmos_here = os.path.dirname(os.path.abspath(__file__))
for _atmos_relative in (("Atmos", "nuke"), ("aeTools", "Atmos", "nuke")):
    _atmos_path = os.path.join(_atmos_here, *_atmos_relative)
    if (os.path.isfile(os.path.join(_atmos_path, "aedryice_nuke.py"))
            and os.path.isfile(os.path.join(_atmos_path, "resources", "aedryice_noise_atlas.exr"))):
        nuke.pluginAddPath(_atmos_path)
        break
# END aeAtmos integration
