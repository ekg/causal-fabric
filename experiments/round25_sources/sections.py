from . import core
PREFIX="R25SRC-"; CAPS=core.CAPS
def build_results(): return {"lane":"round25_sources","owner":"round25-sources","round":25,"prefix":PREFIX,**core.build_all()}
