import pytest

from custom_components.emporia_vue.binary_sensor import EmporiaChargerScheduleBinarySensor
from pyemvue.device import ChargerDevice, VueDevice


class FakeCoordinator:
    def __init__(self, charger):
        self.data = {str(charger.device_gid): charger}
        self.last_update_success = True

    def async_add_listener(self, update_callback, context=None):
        return lambda: None


@pytest.fixture
def charger_device():
    device = VueDevice()
    device.device_gid = 101
    device.device_name = "EV Charger"
    device.model = "EV Charger"
    device.firmware = "test"
    device.ev_charger = ChargerDevice(gid=101)
    return device


def test_schedule_sensor_exposes_observed_load_schedule(charger_device):
    charger = ChargerDevice(gid=101)
    charger.schedules_enabled = True
    charger.next_scheduled_event_text = "Scheduled to turn off at 2:00 pm."
    charger.energy_management_overridden = False
    coordinator = FakeCoordinator(charger)

    entity = EmporiaChargerScheduleBinarySensor(coordinator, charger_device)

    assert entity.is_on is True
    assert entity.extra_state_attributes == {
        "next_scheduled_event": "Scheduled to turn off at 2:00 pm.",
        "energy_management_overridden": False,
    }
    assert entity.unique_id == "emporia_vue.charger_schedule_101"
    assert entity.device_info["identifiers"] == {("emporia_vue", "101-1,2,3")}


def test_schedule_sensor_is_unknown_when_api_omits_schedule_state(charger_device):
    charger = ChargerDevice(gid=101)
    coordinator = FakeCoordinator(charger)

    entity = EmporiaChargerScheduleBinarySensor(coordinator, charger_device)

    assert entity.is_on is None
    assert entity.extra_state_attributes == {
        "next_scheduled_event": None,
        "energy_management_overridden": None,
    }
