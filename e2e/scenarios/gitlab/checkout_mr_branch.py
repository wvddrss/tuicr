#!/usr/bin/env python3
# `B` (and `:checkout`) on a GitLab MR checks out the MR's source branch in the local checkout through
# `glab mr checkout`. Baseline: `B` is unbound and `:checkout` is an unknown command, so glab is never called.
from e2e import Scenario, repos, scenario, wait_cmd


@scenario
def main(s: Scenario) -> None:
    repo = repos.pr_repo(s.dir / "repo", origin="https://gitlab.com/octo/demo.git")
    start_branch = repos.git(repo, "branch", "--show-current")
    tui = s.start("pr", "1", cwd=repo)
    tui.wait_for("PR Description", 20)

    tui.keys("B")
    tui.wait_for("Checked out feature/greet")  # else: B did not run the checkout
    tui.forge_expect(r"\"mr\", \"checkout\", \"1\"")
    assert repos.git(repo, "branch", "--show-current") == "feature/greet", "MR branch was not checked out"

    # the same through the command line, back on the starting branch (the first message is still on screen, so
    # wait on the fake's call log and the branch, not on the message)
    repos.git(repo, "checkout", "-q", start_branch)
    mark = tui.forge_mark()
    tui.cmd("checkout")
    tui.wait_forge_log(r"\"mr\", \"checkout\", \"1\"", since=mark)  # else: :checkout is not a command
    wait_cmd(10, lambda: repos.git(repo, "branch", "--show-current") == "feature/greet")
    tui.quit()
