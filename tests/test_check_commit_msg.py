import pytest

from check_commit_msg import is_valid_subject


@pytest.mark.parametrize(
    "subject",
    [
        "feat: add parser",
        "fix(parser): keep restriction kind",
        "docs!: drop old guide",
        "refactor(domain)!: rename entity",
        "chore: update lockfile",
        "Merge branch 'master' into feat/x",
        'Revert "feat: add parser"',
        "fixup! feat: add parser",
    ],
)
def test_accepts_conventional_and_git_generated_subjects(subject: str) -> None:
    assert is_valid_subject(subject)


@pytest.mark.parametrize(
    "subject",
    [
        "",
        "add parser",
        "feature: add parser",
        "feat:add parser",
        "feat: ",
        "Feat: add parser",
        "feat(): add parser",
    ],
)
def test_rejects_non_conventional_subjects(subject: str) -> None:
    assert not is_valid_subject(subject)
