"""Which ISO 15118-20 control mode the EVCC takes from what the SECC offers."""

from typing import List, Optional

from iso15118.shared.messages.enums import ControlMode, ParameterName
from iso15118.shared.messages.iso15118_20.common_messages import ParameterSet


def offered_control_modes(parameter_set: ParameterSet) -> List[ControlMode]:
    """The control modes one parameter set offers, in the SECC's order."""
    return [
        ControlMode(param.int_value)
        for param in parameter_set.parameters
        if param.name == ParameterName.CONTROL_MODE
    ]


def pick_control_mode(
    offered: List[ControlMode], wanted: Optional[ControlMode], force: bool = False
) -> Optional[ControlMode]:
    """The mode to use, or None when there is none the EV accepts.

    `wanted` is the EV config's controlMode. Set, the EV takes that mode and no
    other: a test that asks for Scheduled must not quietly run Dynamic. Unset,
    Dynamic is preferred when offered — some chargers offer both
    in one parameter set but only complete ScheduleExchange in Dynamic, and
    Scheduled there crashes in PowerDelivery (scheduled_params is None) — else
    the last offered mode.

    `force` (config forceControlMode, conformance probes only) takes `wanted`
    even when the SECC does not offer it, to see how the SECC answers.
    """
    if force and wanted is not None:
        return wanted
    if not offered:
        return None
    if wanted is not None:
        return wanted if wanted in offered else None
    return ControlMode.DYNAMIC if ControlMode.DYNAMIC in offered else offered[-1]
