from __future__ import annotations

from .common import WareraModel


class UpgradeConstruction(WareraModel):
    """
    A building construction in progress.

    Every live sample so far was empty, so no fields beyond ``id`` are known; any
    returned keys are kept and readable through ``model_extra``.
    """
