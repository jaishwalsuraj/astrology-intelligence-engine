from datetime import datetime
from types import SimpleNamespace

import pytest

from astrology_engine.adapters.jyotishganit import JyotishganitAdapter
from astrology_engine.models import BirthData


class FakeUpstream:
    __version__ = "0.1.7"

    @staticmethod
    def calculate_birth_chart(**kwargs):
        FakeUpstream.kwargs = kwargs
        return object()

    @staticmethod
    def get_birth_chart_json(chart):
        return {"@type": "VedicBirthChart", "planets": []}


def test_adapter_resolves_iana_timezone_and_returns_provenance(monkeypatch):
    import astrology_engine.adapters.jyotishganit as adapter_module

    monkeypatch.setattr(adapter_module, "import_module", lambda name: FakeUpstream)
    monkeypatch.setattr(
        adapter_module.metadata,
        "version",
        lambda name: "0.1.7",
    )
    birth = BirthData(
        local_datetime="1990-12-09T09:20:00",
        timezone="Asia/Kolkata",
        latitude=25.5,
        longitude=86.0,
        place_name="Begusarai, Bihar, India",
    )

    result = JyotishganitAdapter().calculate_chart(birth, name="Sample")

    assert result.calculation_type == "vedic_birth_chart"
    assert result.data["@type"] == "VedicBirthChart"
    assert result.metadata.engine_version == "0.1.7"
    assert result.metadata.settings["timezone_offset_hours"] == 5.5
    assert FakeUpstream.kwargs["birth_date"] == datetime(1990, 12, 9, 9, 20)
    assert FakeUpstream.kwargs["name"] == "Sample"


def test_adapter_rejects_aware_datetime(monkeypatch):
    import astrology_engine.adapters.jyotishganit as adapter_module

    monkeypatch.setattr(adapter_module, "import_module", lambda name: FakeUpstream)
    birth = BirthData(
        local_datetime="1990-12-09T09:20:00+05:30",
        timezone="Asia/Kolkata",
        latitude=25.5,
        longitude=86.0,
    )

    with pytest.raises(ValueError, match="without a UTC offset"):
        JyotishganitAdapter().calculate_chart(birth)


def test_adapter_rejects_invalid_timezone(monkeypatch):
    import astrology_engine.adapters.jyotishganit as adapter_module

    monkeypatch.setattr(adapter_module, "import_module", lambda name: FakeUpstream)
    birth = BirthData(
        local_datetime="1990-12-09T09:20:00",
        timezone="Not/A_Timezone",
        latitude=25.5,
        longitude=86.0,
    )

    with pytest.raises(ValueError, match="Unknown IANA timezone"):
        JyotishganitAdapter().calculate_chart(birth)
