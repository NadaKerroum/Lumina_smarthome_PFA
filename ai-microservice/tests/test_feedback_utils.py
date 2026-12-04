import json
import os
from datetime import date, datetime

import pytest

from app.api import feedback_utils as fu




@pytest.fixture
def isolated_paths(tmp_path, monkeypatch):
    """
    Redirige tous les chemins de fichiers utilisés par le module vers un
    répertoire temporaire, pour ne jamais toucher les vraies données.
    """
    missed_path = tmp_path / "missed_notifications.json"
    counter_path = tmp_path / "real_count.txt"
    flag_path = tmp_path / "data_ready.flag"
    excel_path = tmp_path / "smarthome_enrichi.xlsx"

    monkeypatch.setattr(fu, "MISSED_PATH", str(missed_path))
    monkeypatch.setattr(fu, "COUNTER_PATH", str(counter_path))
    monkeypatch.setattr(fu, "FLAG_PATH", str(flag_path))
    monkeypatch.setattr(fu, "EXCEL_PATH", str(excel_path))

    return {
        "missed": missed_path,
        "counter": counter_path,
        "flag": flag_path,
        "excel": excel_path,
    }



class TestRealCount:

    def test_get_real_count_no_file_returns_zero(self, isolated_paths):
        assert fu.get_real_count() == 0

    def test_get_real_count_reads_existing_value(self, isolated_paths):
        isolated_paths["counter"].write_text("42")
        assert fu.get_real_count() == 42

    def test_get_real_count_empty_file_returns_zero(self, isolated_paths):
        isolated_paths["counter"].write_text("")
        assert fu.get_real_count() == 0

    def test_increment_real_count_from_zero(self, isolated_paths):
        assert fu.increment_real_count() == 1
        assert isolated_paths["counter"].read_text() == "1"

    def test_increment_real_count_multiple_calls(self, isolated_paths):
        fu.increment_real_count()
        fu.increment_real_count()
        result = fu.increment_real_count()
        assert result == 3
        assert fu.get_real_count() == 3




class TestClientLocation:

    def test_returns_provided_coordinates_directly(self):
        lat, lon = fu.get_client_location(lat=48.85, lon=2.35)
        assert (lat, lon) == (48.85, 2.35)

    def test_falls_back_to_geocoder_when_no_coords(self, monkeypatch):
        class FakeGeocoder:
            ok = True
            latlng = [40.71, -74.00]

        monkeypatch.setattr(fu.geocoder, "ip", lambda _: FakeGeocoder())
        assert fu.get_client_location() == [40.71, -74.00]

    def test_falls_back_to_default_when_geocoder_fails(self, monkeypatch):
        class FakeGeocoder:
            ok = False
            latlng = None

        monkeypatch.setattr(fu.geocoder, "ip", lambda _: FakeGeocoder())
        assert fu.get_client_location() == (34.68, -1.91)

    def test_falls_back_to_default_on_exception(self, monkeypatch):
        def boom(_):
            raise ConnectionError("no network")

        monkeypatch.setattr(fu.geocoder, "ip", boom)
        assert fu.get_client_location() == (34.68, -1.91)




class TestSunTimesAndContext:

    def test_get_sun_times_returns_hh_mm_strings(self):
        sunrise, sunset = fu.get_sun_times(48.85, 2.35)
        assert len(sunrise) == 5 and sunrise[2] == ":"
        assert len(sunset) == 5 and sunset[2] == ":"

    def test_feedback_context_daylight_true_at_noon(self, monkeypatch):
        monkeypatch.setattr(fu, "get_client_location", lambda lat=None, lon=None: (48.85, 2.35))
        monkeypatch.setattr(fu, "get_sun_times", lambda lat, lon: ("07:00", "20:00"))

        class FakeDatetime(datetime):
            @classmethod
            def now(cls):
                return cls(2026, 6, 1, 12, 0)

        monkeypatch.setattr(fu, "datetime", FakeDatetime)

        ctx = fu.get_feedback_context()
        assert ctx["is_daylight"] == 1
        assert ctx["hour_now"] == 12
        assert ctx["sunrise"] == "07:00"
        assert ctx["sunset"] == "20:00"

    def test_feedback_context_daylight_false_at_night(self, monkeypatch):
        monkeypatch.setattr(fu, "get_client_location", lambda lat=None, lon=None: (48.85, 2.35))
        monkeypatch.setattr(fu, "get_sun_times", lambda lat, lon: ("07:00", "20:00"))

        class FakeDatetime(datetime):
            @classmethod
            def now(cls):
                return cls(2026, 6, 1, 23, 0)

        monkeypatch.setattr(fu, "datetime", FakeDatetime)

        ctx = fu.get_feedback_context()
        assert ctx["is_daylight"] == 0
        assert ctx["hour_now"] == 23




class TestLoadSaveMissed:

    def test_load_missed_no_file_returns_empty_dict(self, isolated_paths):
        assert fu.load_missed() == {}

    def test_load_missed_empty_file_returns_empty_dict(self, isolated_paths):
        isolated_paths["missed"].write_text("")
        assert fu.load_missed() == {}

    def test_load_missed_invalid_json_returns_empty_dict(self, isolated_paths):
        isolated_paths["missed"].write_text("{not valid json")
        assert fu.load_missed() == {}

    def test_load_missed_reads_existing_data(self, isolated_paths):
        payload = {"user-1": [{"equipementId": 1, "missedAt": "2026-01-01T00:00:00"}]}
        isolated_paths["missed"].write_text(json.dumps(payload))
        assert fu.load_missed() == payload

    def test_save_missed_creates_file_and_directory(self, tmp_path, monkeypatch):
        nested_path = tmp_path / "nested" / "dir" / "missed.json"
        monkeypatch.setattr(fu, "MISSED_PATH", str(nested_path))

        fu.save_missed({"user-1": []})

        assert nested_path.exists()
        assert json.loads(nested_path.read_text()) == {"user-1": []}

    def test_save_missed_handles_accents_correctly(self, isolated_paths):
        payload = {"user-1": [{"message": "Voulez-vous allumer la lumière ?"}]}
        fu.save_missed(payload)
        # ensure_ascii=False -> les accents doivent rester lisibles, non échappés
        raw = isolated_paths["missed"].read_text(encoding="utf-8")
        assert "lumière" in raw




class TestAddMissedNotif:

    def test_adds_notif_for_new_user(self, isolated_paths):
        notif = {"equipementId": 1, "missedAt": "2026-01-01T00:00:00"}
        fu.add_missed_notif("user-1", notif)

        data = fu.load_missed()
        assert data["user-1"] == [notif]

    def test_does_not_duplicate_identical_notif(self, isolated_paths):
        notif = {"equipementId": 1, "missedAt": "2026-01-01T00:00:00"}
        fu.add_missed_notif("user-1", notif)
        fu.add_missed_notif("user-1", notif)

        data = fu.load_missed()
        assert len(data["user-1"]) == 1

    def test_adds_second_distinct_notif_for_same_user(self, isolated_paths):
        notif1 = {"equipementId": 1, "missedAt": "2026-01-01T00:00:00"}
        notif2 = {"equipementId": 2, "missedAt": "2026-01-01T00:00:00"}
        fu.add_missed_notif("user-1", notif1)
        fu.add_missed_notif("user-1", notif2)

        data = fu.load_missed()
        assert len(data["user-1"]) == 2

    def test_does_not_crash_on_malformed_existing_entry(self, isolated_paths):
        # Simule une ancienne entrée mal formée (sans "equipementId")
        isolated_paths["missed"].write_text(
            json.dumps({"user-1": [{"someOtherKey": "legacy"}]})
        )
        notif = {"equipementId": 1, "missedAt": "2026-01-01T00:00:00"}

        fu.add_missed_notif("user-1", notif)  # ne doit pas lever de KeyError

        data = fu.load_missed()
        assert notif in data["user-1"]
        assert len(data["user-1"]) == 2




class TestGetMissedNotifs:

    def test_returns_empty_list_for_unknown_user(self, isolated_paths):
        assert fu.get_missed_notifs("ghost-user") == []

    def test_returns_notifs_for_known_user(self, isolated_paths):
        notif = {"equipementId": 1, "missedAt": "2026-01-01T00:00:00"}
        fu.add_missed_notif("user-1", notif)
        assert fu.get_missed_notifs("user-1") == [notif]




class TestDeleteMissedNotif:

    def test_deletes_matching_notif(self, isolated_paths):
        notif1 = {"equipementId": 1, "missedAt": "2026-01-01T00:00:00"}
        notif2 = {"equipementId": 2, "missedAt": "2026-01-01T00:00:00"}
        fu.add_missed_notif("user-1", notif1)
        fu.add_missed_notif("user-1", notif2)

        fu.delete_missed_notif("user-1", 1)

        data = fu.load_missed()
        assert data["user-1"] == [notif2]

    def test_delete_unknown_user_does_not_raise(self, isolated_paths):
        # ne doit rien faire (pas d'exception) si l'utilisateur n'existe pas
        fu.delete_missed_notif("ghost-user", 1)
        assert fu.load_missed() == {}

    def test_delete_nonexistent_equipement_id_keeps_list_intact(self, isolated_paths):
        notif = {"equipementId": 1, "missedAt": "2026-01-01T00:00:00"}
        fu.add_missed_notif("user-1", notif)

        fu.delete_missed_notif("user-1", 999)

        data = fu.load_missed()
        assert data["user-1"] == [notif]

    def test_does_not_crash_on_malformed_existing_entry(self, isolated_paths):
        isolated_paths["missed"].write_text(
            json.dumps({"user-1": [{"someOtherKey": "legacy"}]})
        )
        fu.delete_missed_notif("user-1", 1)  # ne doit pas lever de KeyError

        data = fu.load_missed()
        # l'entrée malformée n'a pas "equipementId" == 1, donc elle reste
        assert data["user-1"] == [{"someOtherKey": "legacy"}]



class TestReplaceWithRealExcel:

    def test_returns_dataset_full_when_flag_exists(self, isolated_paths):
        isolated_paths["flag"].write_text("done")

        result = fu.replace_with_real_excel(
            equipment="Lumiere", hour=10, temperature=21,
            is_daylight=1, day_type="normal", action=1,
        )
        assert result == "dataset_full"

    def test_returns_ignored_for_invalid_action_type(self, isolated_paths):
        result = fu.replace_with_real_excel(
            equipment="Lumiere", hour=10, temperature=21,
            is_daylight=1, day_type="normal", action="not-a-number",
        )
        assert result == "ignored"

    def test_returns_ignored_for_out_of_range_action(self, isolated_paths):
        result = fu.replace_with_real_excel(
            equipment="Lumiere", hour=10, temperature=21,
            is_daylight=1, day_type="normal", action=5,
        )
        assert result == "ignored"