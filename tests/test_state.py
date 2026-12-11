import pytest

from tunnel.state import ConnectionState, InvalidTransition, transition


def test_happy_path_transitions():
    state = transition(ConnectionState.DISCONNECTED, ConnectionState.CONNECTING)
    state = transition(state, ConnectionState.CONNECTED)
    state = transition(state, ConnectionState.DISCONNECTING)
    state = transition(state, ConnectionState.DISCONNECTED)
    assert state is ConnectionState.DISCONNECTED


def test_invalid_transition_is_rejected():
    with pytest.raises(InvalidTransition):
        transition(ConnectionState.DISCONNECTED, ConnectionState.CONNECTED)


def test_error_can_recover_to_disconnected():
    assert transition(ConnectionState.ERROR, ConnectionState.DISCONNECTED) is ConnectionState.DISCONNECTED
