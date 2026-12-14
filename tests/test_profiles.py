import pytest

from shakedown.profiles import ProfileError, _validate, builtin_profiles

EXPECTED = {"so101", "openarm", "fr3", "unitree_g1", "wuji_hand"}


def test_builtin_profiles_load():
    profiles = builtin_profiles()
    assert EXPECTED <= set(profiles)


@pytest.mark.parametrize("robot_id", sorted(EXPECTED))
def test_profiles_are_conservative(robot_id):
    profile = builtin_profiles()[robot_id]
    assert 0 < profile.safety["speed_scale"] <= 0.5
    assert profile.safety["joint_limit_margin_deg"] > 0


def test_humanoids_require_dry_run():
    for profile in builtin_profiles().values():
        if profile.type == "humanoid":
            assert profile.safety.get("require_dry_run") is True


def test_endurance_and_payload_are_never_default():
    for profile in builtin_profiles().values():
        assert "endurance" not in profile.suites
        assert "payload" not in profile.suites


def _minimal(**overrides):
    data = {
        "id": "x",
        "name": "X",
        "type": "arm",
        "adapter": "lerobot",
        "safety": {
            "speed_scale": 0.5,
            "max_motor_temperature_c": 55,
            "joint_limit_margin_deg": 5,
        },
        "suites": ["joint_health"],
    }
    data.update(overrides)
    return data


def test_rejects_unknown_adapter():
    with pytest.raises(ProfileError, match="adapter"):
        _validate(_minimal(adapter="telepathy"), "test")


def test_rejects_unknown_suite():
    with pytest.raises(ProfileError, match="suites"):
        _validate(_minimal(suites=["joint_health", "teleport"]), "test")


def test_rejects_unsafe_speed_scale():
    data = _minimal()
    data["safety"]["speed_scale"] = 2.0
    with pytest.raises(ProfileError, match="speed_scale"):
        _validate(data, "test")


def test_openarm_is_bimanual():
    profile = builtin_profiles()["openarm"]
    assert profile.bimanual
    assert profile.arms == ["right", "left"]


def test_rejects_duplicate_arms():
    with pytest.raises(ProfileError, match="arms"):
        _validate(_minimal(arms=["right", "right"]), "test")
