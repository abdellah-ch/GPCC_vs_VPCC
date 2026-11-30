from .gpcc import GPCC
from .vpcc import VPCC

CODECS = {"gpcc": GPCC, "vpcc": VPCC}


def make_codec(key: str, full_cfg: dict):
    return CODECS[key](full_cfg[key], full_cfg)
