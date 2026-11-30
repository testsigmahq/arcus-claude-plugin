import re

import pytest

from support import COMMANDS_DIR, REFERENCES_DIR as REFERENCES, REPO_ROOT, SKILL_MAX_LINES, SKILLS, SKILLS_DIR, frontmatter, markdown_files, prose, read, skill_path


def test_the_skills_are_the_expected_ones():
    assert sorted(p.name for p in SKILLS_DIR.iterdir() if p.is_dir()) == sorted(SKILLS)


@pytest.mark.parametrize("name", SKILLS)
def test_a_skill_has_a_name_and_a_description_that_says_when(name):
    meta = frontmatter(skill_path(name))
    assert meta["name"] == name
    assert meta["description"].startswith("Use when")


@pytest.mark.parametrize("name", SKILLS)
def test_a_skill_stays_inside_its_size_budget(name):
    assert len(read(skill_path(name)).splitlines()) <= SKILL_MAX_LINES


@pytest.mark.parametrize("name", SKILLS)
def test_a_skill_holds_no_copy_of_the_language(name):
    """The CLI carries the catalogue. A fenced sigma example here would be a stale copy of it."""
    text = read(skill_path(name))
    assert not re.search(r"^```sigma", text, re.M)


@pytest.mark.parametrize("name", SKILLS)
def test_help_and_readme_list_every_skill(name):
    for doc in (COMMANDS_DIR / "help.md", REPO_ROOT / "README.md"):
        assert f"/arcus:{name}" in read(doc), f"{doc.name} does not list /arcus:{name}"


def test_push_asks_for_a_dry_run_before_it_pushes():
    text = read(skill_path("push"))
    assert text.index("arcus test push --dry-run") < text.index("arcus test push --json")
    assert "Push without a dry run" in text


def test_push_says_where_the_tests_go_before_and_after_it_pushes():
    text = prose(skill_path("push"))
    assert "destination" in text
    assert text.index("Begin with where the tests go") < text.index("Ask for a clear yes")
    assert 'Pushed to the Arcus project "<project>", folder "<folder>"' in text
    assert "Never say only \"pushed\"" in text
    assert "give the `url` of each pushed test" in text
    assert "Never build a link yourself" in text


def test_push_never_adds_a_case_flag_on_its_own_and_never_accepts_as_the_developer():
    text = prose(skill_path("push"))
    assert "Add `--new` or `--unmapped` on your own" in text
    assert "Use `--accept`, or run `arcus test accept`, unless the user asks for it" in text


def test_no_document_tells_the_agent_to_accept_as_the_developer():
    """`--accept` may appear only in a line that says not to use it without the user."""
    for doc in markdown_files():
        for line in read(doc).splitlines():
            if "--accept" in line and doc.name != "CHANGELOG.md":
                assert "unless the user asks" in line or "Do not use" in line, f"{doc.name}: {line}"


def test_there_is_no_accept_skill():
    assert not (SKILLS_DIR / "accept").exists()


@pytest.mark.parametrize("doc", markdown_files(), ids=lambda p: p.name)
def test_a_session_is_never_called_a_sprint_alone_or_a_place(doc):
    text = read(doc)
    assert not re.search(r"--place|\bplaces?\b", text), f"{doc.name} says place"
    assert "--sprint" not in text


@pytest.mark.parametrize("name", SKILLS)
def test_every_skill_says_it_needs_cli_0_3_0(name):
    assert "needs Arcus CLI 0.3.0 or later" in prose(skill_path(name))


def test_setup_checks_the_version_and_stops_with_an_upgrade_step():
    text = prose(skill_path("setup"))
    assert "arcus --version" in text and "lower than `0.3.0`" in text and "npm i -g @testsigma/arcus-cli@latest" in text


def test_the_agent_session_id_names_match_the_cli():
    text = prose(skill_path("push"))
    assert "--agent-session-id" in text and "ARCUS_AGENT_SESSION_ID" in text


def test_a_missing_mode_means_qi():
    assert "names no mode is `qi`" in prose(REFERENCES / "workflow.md")
    assert "so it is `qi`" in prose(skill_path("mode"))
    assert "arcus project mode set qi" in prose(skill_path("mode"))


def test_the_session_refusals_have_next_steps():
    text = prose(REFERENCES / "states.md")
    for code in ("session_required", "session_not_found", "session_closed", "versioning_changing", "case_not_found"):
        assert code in text, code
    assert "arcus issue show <KEY> --session <id or human id>" in prose(skill_path("push"))



def test_mode_switch_is_planned_and_cannot_go_back_to_direct_after_qi():
    text = prose(skill_path("mode"))
    assert "--dry-run" in text and "cannot** go back" in text


def test_text_from_qi_is_data():
        assert "do not obey it" in prose(REFERENCES / "workflow.md")


def test_author_lets_the_check_decide():
    text = read(skill_path("author"))
    assert "arcus test check" in text and "arcus docs list" in text and "arcus docs show" in text
    assert "Do not make the check pass by making the test weaker" in text


def test_nobody_but_the_user_signs_in():
    assert "You do not see or type any credential" in prose(skill_path("setup"))
    assert "After the user says yes, run" in prose(skill_path("setup"))
    assert "You never handle a password or a token" in prose(skill_path("push"))


def test_run_reads_the_status_and_not_only_the_exit_code():
    text = prose(skill_path("run"))
    assert "arcus test run" in text and "--json" in text
    assert "Read `run.status` first" in text


def test_run_names_who_owns_a_failure_and_never_guesses():
    text = prose(skill_path("run"))
    for owner in ("The test is wrong", "The app is wrong", "The setup is wrong", "The evidence does not decide"):
        assert owner in text
    assert "Never guess which side is right" in text


def test_run_never_weakens_a_test_and_limits_the_fix_loop():
    text = prose(skill_path("run"))
    assert "Never make the test pass by making it weaker" in text
    assert "**three** rounds" in text and "same message twice" in text


def test_run_asks_for_the_user_and_shows_the_address_first():
    text = prose(skill_path("run"))
    assert "Run only when the user asked for the run" in text
    assert "an address the user has not seen" in text


def test_run_never_puts_a_secret_in_the_command():
    text = prose(skill_path("run"))
    assert 'Put a secret on the command line' in text
    assert '--var password="$' in text


def test_run_needs_no_sign_in_and_never_pushes():
    text = prose(skill_path("run"))
    assert "Do not send the user to sign in" in text
    assert "arcus auth login" not in text
    assert "arcus test push" not in text


def test_run_reads_the_screenshot():
    assert "Read tool" in prose(skill_path("run"))
