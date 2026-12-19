import generate


def days(*counts):
    return [{"contributionCount": c} for c in counts]


def test_empty():
    assert generate.streaks([]) == (0, 0)


def test_current_and_longest():
    assert generate.streaks(days(1, 1, 1, 0, 2, 3)) == (2, 3)


def test_today_without_activity_keeps_streak():
    assert generate.streaks(days(0, 4, 5, 0)) == (2, 2)


def test_broken_streak():
    assert generate.streaks(days(3, 3, 0, 0)) == (0, 2)
