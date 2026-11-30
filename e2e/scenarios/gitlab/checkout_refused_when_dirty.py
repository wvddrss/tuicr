#!/usr/bin/env python3
# `B` refuses to check out the MR branch while tracked files have uncommitted changes: it says so and never calls
# `glab mr checkout`. Baseline: `B` is unbound, so the message never appears.
from e2e import Scenario, repos, scenario


@scenario
def main(s: Scenario) -> None:
    repo = repos.pr_repo(s.dir / "repo", origin="https://gitlab.com/octo/demo.git")
    start_branch = repos.git(repo, "branch", "--show-current")
    repos.write(repo / "README.md", "# demo\nlocal edit\n")
    tui = s.start("pr", "1", cwd=repo)
    tui.wait_for("PR Description", 20)

    tui.keys("B")
    tui.wait_for("uncommitted changes")  # else: B did not run the dirty-tree guard
    tui.forge_reject(r"\"mr\", \"checkout\"")
    assert repos.git(repo, "branch", "--show-current") == start_branch, "branch changed despite a dirty tree"
    tui.quit()
