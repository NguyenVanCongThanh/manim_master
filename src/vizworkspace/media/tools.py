import shutil

from vizworkspace.core.paths import ROOT


def tool(name):
    local = ROOT / ".native" / "env" / "bin" / name
    return shutil.which(name) or (str(local) if local.exists() else None)
