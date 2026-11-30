"""Place the aeAtmos plug-in in a new or existing aeTools installation."""

import argparse
import ast
import os
import re
import shutil
import stat
import tempfile
from pathlib import Path


BEGIN = "# BEGIN aeAtmos integration"
END = "# END aeAtmos integration"
BLOCK = re.compile(r"(?ms)^" + re.escape(BEGIN) + r"\n.*?^" + re.escape(END) + r"$")
WALK = "for root, dirs, files in os.walk(dirname):\n    nuke.pluginAddPath(root)"
PRUNED_WALK = (
    "for root, dirs, files in os.walk(dirname):\n"
    "    if 'Atmos' in dirs:\n"
    "        dirs.remove('Atmos')\n"
    "    nuke.pluginAddPath(root)"
)


def merge_block(text, block):
    if BLOCK.search(text):
        return BLOCK.sub(lambda _: block, text, count=1)
    return text + ("\n" if text and not text.endswith("\n\n") else "") + block + "\n"


def registration(path, block, prune=False):
    original = path.read_bytes() if path.is_file() else b""
    encoding = "utf-8-sig" if original.startswith(b"\xef\xbb\xbf") else "utf-8"
    newline = "\r\n" if b"\r\n" in original else "\n"
    text = original.decode(encoding).replace("\r\n", "\n")
    if text and not text.endswith("\n"):
        text += "\n"
    if prune:
        text = text.replace(WALK, PRUNED_WALK)
    updated = merge_block(text, block)
    compile(updated, str(path), "exec")
    return updated.replace("\n", newline).encode(encoding)


def write_registration(path, content):
    if path.is_file() and path.read_bytes() == content:
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        temporary.write(content)
    staged = Path(temporary.name)
    try:
        if path.is_file():
            staged.chmod(stat.S_IMODE(path.stat().st_mode))
        os.replace(staged, path)
    finally:
        staged.unlink(missing_ok=True)


def has_suite_path(path, suite):
    if not path.is_file():
        return False
    for node in ast.walk(ast.parse(path.read_bytes(), filename=str(path))):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "pluginAddPath" and node.args
                and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
            value = node.args[0].value.replace("\\", "/").rstrip("/")
            if value == suite.name or value == f"./{suite.name}" or value == suite.as_posix():
                return True
    return False


def install(nuke_dir):
    source = Path(__file__).resolve().parent
    source_suite = source.parent
    if not (source / "nuke" / "aedryice_nuke.py").is_file():
        raise RuntimeError("The aeAtmos release files are missing from this download.")

    nuke_dir = nuke_dir.expanduser().resolve()
    canonical = nuke_dir / "Aitor_Echeveste"
    legacy = nuke_dir / "AitorEcheveste"
    suite = legacy if legacy.is_dir() and not canonical.is_dir() else canonical
    destination = suite / ("aeTools/Atmos" if suite == legacy else "Atmos")
    suite_exists = suite.is_dir()
    updates = {}
    for name in ("init.py", "menu.py"):
        template = source_suite.joinpath(name).read_text(encoding="utf-8")
        block = BLOCK.search(template)
        if block is None:
            raise RuntimeError(f"aeAtmos registration is missing from the suite's {name}.")
        if suite_exists:
            path = suite / name
            updates[path] = registration(path, block.group(), prune=name == "init.py")

    root_init = nuke_dir / "init.py"
    root_block = (
        BEGIN + "\n"
        "import os\n"
        "import nuke\n\n"
        f"_atmos_suite = os.path.join(os.path.dirname(os.path.abspath(__file__)), {suite.name!r})\n"
        "if os.path.isdir(_atmos_suite) and _atmos_suite not in nuke.pluginPath():\n"
        "    nuke.pluginAddPath(_atmos_suite)\n"
        + END
    )
    if not has_suite_path(root_init, suite):
        updates[root_init] = registration(root_init, root_block)

    ignore = shutil.ignore_patterns(".runtime", "__pycache__", ".DS_Store")
    if not suite_exists:
        shutil.copytree(source_suite, suite, ignore=ignore)
    elif source != destination.resolve():
        shutil.copytree(source, destination, dirs_exist_ok=True, ignore=ignore)

    for path, content in updates.items():
        write_registration(path, content)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nuke-dir", type=Path, default=Path.home() / ".nuke")
    print(install(parser.parse_args().nuke_dir))
