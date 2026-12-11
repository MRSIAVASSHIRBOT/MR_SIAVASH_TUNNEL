"""Small connection state model; it does not control the operating system."""
from enum import StrEnum


class ConnectionState(StrEnum):
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    DISCONNECTING = "disconnecting"
    ERROR = "error"
    UNKNOWN = "unknown"


_ALLOWED: dict[ConnectionState, set[ConnectionState]] = {
    ConnectionState.DISCONNECTED: {ConnectionState.CONNECTING, ConnectionState.UNKNOWN},
    ConnectionState.CONNECTING: {
        ConnectionState.CONNECTED, ConnectionState.DISCONNECTED, ConnectionState.ERROR,
        ConnectionState.UNKNOWN,
    },
    ConnectionState.CONNECTED: {
        ConnectionState.DISCONNECTING, ConnectionState.ERROR, ConnectionState.UNKNOWN,
    },
    ConnectionState.DISCONNECTING: {
        ConnectionState.DISCONNECTED, ConnectionState.ERROR, ConnectionState.UNKNOWN,
    },
    ConnectionState.ERROR: {ConnectionState.DISCONNECTED, ConnectionState.CONNECTING, ConnectionState.UNKNOWN},
    ConnectionState.UNKNOWN: {
        ConnectionState.DISCONNECTED, ConnectionState.CONNECTING, ConnectionState.ERROR,
    },
}


class InvalidTransition(ValueError):
    """Raised when a requested state transition is not allowed."""


def transition(current: ConnectionState, target: ConnectionState) -> ConnectionState:
    """Return target if the transition is valid; otherwise raise InvalidTransition."""
    if target not in _ALLOWED[current]:
        raise InvalidTransition(f"Transition from {current.value} to {target.value} is not allowed.")
    return target
