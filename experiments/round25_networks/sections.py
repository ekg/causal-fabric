from . import core
PREFIX="R25NET-"; CAPS=core.CAPS
def build_results(): return {"lane":"round25_networks","owner":"round25-networks","round":25,"prefix":PREFIX,**core.build_all()}
