# Track changes as GitHub issues

*26 December 2026.*

**Problem:** the plan says what to build and how far it is. It does not show how the work went: the reviews, the extra fixes and the changes that belong to no step.

**Options:**
- **Jira:** the most features, and used by many teams. It needs an app to connect GitHub, which did not load, and a second place to look.
- **GitHub Issues in each repository:** close to the code, but one change often touches several repositories, and the same number would exist four times.
- **GitHub Issues in `spend-cairn` only:** one list and one set of numbers for all four repositories. Merging can close an issue by itself.

**Decision:** GitHub Issues in `spend-cairn`, with a board in GitHub Projects.
- **Structure:** a main epic, one epic for the setup and one for each phase, and one issue for each change. A change in several repositories shares one issue.
- **The number is in every branch, commit and pull request title,** as `AGENTS.md` describes. It is written without `#`, because in the other repositories `#50` means their own number 50.
- **Closing:** the pull request that is merged last closes the issue. Done therefore means merged. A plan step is still ticked only when its proof was shown.
- **The plan stays in charge** of what to build. Issues do not repeat it.
- **Checks:** CI checks the pull request title. A Git hook on the owner's PC checks each commit.
- **Work before this date** was added afterwards from the Git history. Its commits and branches keep their old names.

**Private repositories** were considered, because issues are public too. GitHub's free plan protects `main` only in public repositories, so they stay public, and the privacy rules also cover issues.
