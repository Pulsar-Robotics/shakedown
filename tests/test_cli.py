from shakedown.cli import main


def test_robots_lists_builtin_profiles(capsys):
    assert main(["robots"]) == 0
    out = capsys.readouterr().out
    assert "so101" in out
    assert "openarm" in out


def test_run_is_not_implemented_yet(capsys):
    assert main(["run", "--robot", "so101", "--sim"]) == 2
    assert "arrives with v0.1" in capsys.readouterr().err


def test_run_accepts_viz_flag(capsys):
    assert main(["run", "--robot", "so101", "--sim", "--viz"]) == 2
