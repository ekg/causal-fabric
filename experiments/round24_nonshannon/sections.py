from __future__ import annotations
from . import core
BASELINE="f92944e"; PREFIX="R24NSF-"; CAPS=core.CAPS
def build_results():
    return {"lane":"round24_nonshannon","owner":"round24-nonshannon","round":24,"prefix":PREFIX,**core.build_all()}
