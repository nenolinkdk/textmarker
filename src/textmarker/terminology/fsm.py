"""Small, deterministic state machine for the Terminology window."""
from enum import Enum

class TerminologyState(str, Enum):
    EMPTY='EMPTY'; LOADING='LOADING'; READY='READY'; EDITING='EDITING'; SAVING='SAVING'; ERROR='ERROR'

_TRANSITIONS={
    TerminologyState.EMPTY:{TerminologyState.LOADING,TerminologyState.EDITING},
    TerminologyState.READY:{TerminologyState.LOADING,TerminologyState.EDITING,TerminologyState.SAVING},
    TerminologyState.EDITING:{TerminologyState.SAVING,TerminologyState.LOADING,TerminologyState.READY},
    TerminologyState.LOADING:{TerminologyState.READY,TerminologyState.EMPTY,TerminologyState.ERROR},
    TerminologyState.SAVING:{TerminologyState.READY,TerminologyState.ERROR},
    TerminologyState.ERROR:{TerminologyState.EMPTY,TerminologyState.READY,TerminologyState.LOADING,TerminologyState.EDITING},
}

class TerminologyFSM:
    def __init__(self,state=TerminologyState.EMPTY): self.state=TerminologyState(state)
    def transition(self,state):
        state=TerminologyState(state)
        if state != self.state and state not in _TRANSITIONS[self.state]: raise ValueError(f'Invalid terminology state transition: {self.state} -> {state}')
        self.state=state; return state
