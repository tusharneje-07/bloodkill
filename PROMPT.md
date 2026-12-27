# Build a npkill alternative — BloodKill

Build a high-performance, lightweight, terminal-based alternative to `npkill` named **BloodKill (`bloodkill`)**, using the **Blood programming language**.

The primary objective is to develop a fast filesystem scanner with an interactive Terminal User Interface (TUI) that discovers unnecessary dependency directories, calculates their disk usage, and allows users to safely remove them.

## 1. Research and References

Before starting implementation, thoroughly study the following resources, including their documentation, source code, architecture, and implementation wherever available.

### Blood Programming Language

- Official website: https://blood-lang.org/

Understand its filesystem APIs, memory management, concurrency, compilation, system calls, terminal interaction, and current limitations. Do not assume unsupported language features are available.

### NPKill

- Official website: https://npkill.js.org/
- GitHub repository: https://github.com/voidcosmos/npkill
- Development article: https://dev.to/giuliano1993/npkill-lets-get-rid-of-unused-nodemodules-2o11

Study its scanning algorithm, directory traversal, size calculation, TUI, filtering, deletion mechanism, and performance limitations.

### Additional References

- Fast filesystem traversal — https://github.com/sharkdp/fd
- Parallel directory traversal — https://github.com/Byron/jwalk
- Disk usage analyzer — https://github.com/bootandy/dust
- Terminal disk usage analyzer — https://dev.yorhel.nl/ncdu
- Disk usage analyzer — https://github.com/dundee/gdu
- Interactive disk usage analyzer — https://github.com/Byron/dua-cli
- Ratatui TUI framework — https://ratatui.rs/
- Linux directory traversal system call — https://man7.org/linux/man-pages/man2/getdents.2.html
- Linux file metadata system call — https://man7.org/linux/man-pages/man2/statx.2.html
- GitHub CLI — https://cli.github.com/manual/

Use these projects as architectural and implementation references. Do not blindly copy their implementations.

## 2. GitHub Repository and Development Workflow

Create a new public GitHub repository named `bloodkill` under my authenticated personal GitHub account.

Repository description:

> A high-performance terminal-based dependency directory scanner and disk cleanup utility built with Blood.

Follow a structured GitHub development workflow throughout the project.

- Initialize the repository with a README, `.gitignore`, and appropriate project structure.
- Use `main` as the primary stable branch.
- Create separate feature branches for every meaningful implementation milestone.
- Commit and push changes regularly.
- Follow Conventional Commits.
- Create pull requests for completed features.
- Review the implementation and run relevant tests before merging.
- Merge successful pull requests into `main`.
- Delete completed feature branches after merging.
- Maintain a clean and meaningful commit history.
- Do not wait until the entire project is completed before pushing changes.
- Never commit credentials, generated binaries, or unnecessary build artifacts.

Example branches:

- `feat/filesystem-scanner`
- `feat/parallel-traversal`
- `feat/disk-usage`
- `feat/terminal-ui`
- `feat/safe-deletion`
- `feat/benchmarking`
- `docs/installation`

Example commits:

```text
chore: initialize bloodkill repository
feat(scanner): implement recursive directory traversal
perf(scanner): optimize filesystem traversal
feat(tui): implement interactive directory listing
feat(cleanup): implement safe directory deletion
test(scanner): add filesystem traversal tests
docs: add installation and usage instructions
```

## 3. Core Features

### Filesystem Scanner

Scan the filesystem to discover the following directories:

- `node_modules`
- `venv`
- `.venv`

Support scanning the complete accessible filesystem, a specific directory, or the current working directory.

For every discovered directory, collect:

- Directory name
- Absolute path
- Directory type
- Disk usage
- Scan status
- Deletion status

Allow users to specify additional directory names through CLI arguments.

### High-Performance Scanning Algorithm

Performance is the primary objective of BloodKill.

Research and evaluate:

- Iterative directory traversal
- Parallel directory traversal
- Work-stealing algorithms
- Thread pools
- Native filesystem system calls
- Batched directory entry retrieval
- Efficient metadata collection
- Memory-efficient path handling
- Asynchronous size calculation
- Bounded producer-consumer queues

Select the implementation based on actual benchmarks rather than theoretical performance alone.

Avoid:

- Unnecessary memory allocations
- Repeated filesystem traversal
- Redundant system calls
- Unbounded thread creation
- Excessive synchronization
- Unnecessary external dependencies
- Blocking the terminal interface

Handle symbolic links, permission errors, inaccessible directories, filesystem boundaries, and circular references correctly.

Avoid scanning virtual filesystems such as `/proc`, `/sys`, and `/dev` by default on Linux.

Prevent duplicate results and overlapping disk usage calculations for nested dependency directories.

## 4. Terminal User Interface

Build a proper interactive TUI, not a basic CLI that only prints results.

The interface should display discovered directories in real time while scanning continues in the background.

Example layout:

```text
 BLOODKILL
 ────────────────────────────────────────────────────────────
 Status: Scanning...             Elapsed: 1.42s
 Directories scanned: 24,582     Matches: 128
 Total disk usage: 18.42 GB

 TYPE           SIZE          PATH
 ────────────────────────────────────────────────────────────
 node_modules   2.41 GB       ~/projects/frontend/node_modules
 .venv          1.82 GB       ~/projects/backend/.venv
 node_modules   985 MB        ~/projects/dashboard/node_modules
 venv           642 MB        ~/projects/ai/venv
 node_modules   321 MB        ~/projects/website/node_modules

 ────────────────────────────────────────────────────────────
 ↑↓ Navigate  Space Select  D Delete  S Sort  / Search  Q Quit
```

The TUI must support:

- Keyboard navigation
- Real-time scan results
- Scrollable directory listing
- Multiple directory selection
- Sorting by size, path, and directory type
- Search and filtering
- Scan progress and elapsed time
- Total discovered disk usage
- Selected directory disk usage
- Deletion confirmation
- Deletion progress
- Responsive terminal resizing
- Colored output
- Clean terminal restoration on exit

Do not block scanning while rendering the interface.

Limit unnecessary terminal redraws to reduce CPU usage.

## 5. Safe Directory Deletion

Implement safe and reliable directory removal.

- Never delete directories automatically.
- Require explicit user confirmation.
- Display the complete path before deletion.
- Support single and multiple directory deletion.
- Validate the selected directory before deletion.
- Protect system-critical directories.
- Never follow symbolic links during recursive deletion.
- Handle permission failures gracefully.
- Prevent accidental deletion of parent directories.
- Revalidate directory identity before deletion to reduce filesystem race risks.
- Update the TUI after successful deletion.
- Display reclaimed disk space.

Provide a dry-run mode that does not modify the filesystem.

## 6. CLI Interface

Support both interactive TUI and non-interactive CLI modes.

```bash
bloodkill
bloodkill --path /home
bloodkill --path .
bloodkill --full
bloodkill --type node_modules
bloodkill --type venv,.venv
bloodkill --include target,dist
bloodkill --exclude /home/user/important
bloodkill --threads 8
bloodkill --sort size
bloodkill --no-tui
bloodkill --json
bloodkill --dry-run
bloodkill --version
bloodkill --help
```

These commands represent the intended interface. Implement consistent argument validation and useful error messages.

## 7. Performance Benchmarking

The primary performance goal is to outperform `npkill` while maintaining equivalent scanning accuracy.

Benchmark BloodKill against:

- npkill
- fd
- dust
- gdu
- dua-cli
- ncdu

Measure:

- Total scanning time
- Time to first result
- Directory traversal throughput
- Disk usage calculation time
- Peak memory consumption
- CPU utilization
- Startup time
- Binary size
- TUI responsiveness

Test against different filesystem structures:

- Small projects
- Large monorepos
- Deeply nested directories
- Thousands of dependency directories
- Millions of filesystem entries
- SSD and HDD storage, where available
- Cold and warm filesystem caches

Ensure benchmark comparisons perform equivalent operations. Separate directory discovery benchmarks from disk usage calculation benchmarks.

Create reproducible benchmark scripts and publish the actual results in `BENCHMARKS.md`.

Do not claim BloodKill is faster than existing tools unless measured results demonstrate it.

## 8. Technical Requirements

- Use Blood as the primary programming language.
- Prioritize native compilation.
- Prefer native filesystem APIs.
- Minimize external dependencies.
- Keep startup time as low as possible.
- Optimize CPU and memory consumption.
- Maintain a modular architecture.
- Prioritize Linux support initially.
- Keep the architecture extensible for macOS and Windows.
- Handle filesystem errors without terminating the entire scan.
- Support graceful interruption and cancellation.
- Document whether reported disk usage represents apparent file size or allocated disk space.
- Handle hard links correctly when calculating disk usage.

If Blood lacks essential functionality, investigate officially supported interoperability mechanisms before introducing another programming language.

Do not silently replace Blood with Rust, C, C++, or another language. Document any language limitations and implementation blockers.

## 9. Testing

Implement automated tests covering:

- Directory discovery
- Nested dependency directories
- Empty directories
- Disk usage calculation
- Hard links
- Symbolic links
- Permission errors
- Unicode paths
- Concurrent filesystem changes
- Scan cancellation
- CLI argument validation
- Safe deletion
- Multiple directory selection
- Filesystem boundary handling

Perform deletion tests exclusively inside controlled temporary test directories.

Configure GitHub Actions for automated builds and tests wherever supported by the Blood toolchain.

## 10. Development Milestones

Implement the project incrementally.

1. Research Blood and existing filesystem scanners.
2. Create the GitHub repository and initialize the project.
3. Implement a minimal filesystem scanner.
4. Implement parallel directory traversal.
5. Implement accurate disk usage calculation.
6. Develop the interactive TUI.
7. Implement sorting, filtering, and selection.
8. Implement safe directory deletion.
9. Implement CLI arguments and JSON output.
10. Implement automated tests.
11. Benchmark against existing alternatives.
12. Optimize identified performance bottlenecks.
13. Complete documentation and installation instructions.
14. Publish the first stable GitHub release.

For every milestone, create a feature branch, implement the functionality, test it, commit the changes, push the branch, create a pull request, and merge it into `main`.

## 11. Final Deliverables

- Public `bloodkill` GitHub repository
- Complete Blood source code
- Functional interactive TUI
- Standalone executable, if supported by the toolchain
- Installation and build instructions
- README.md
- BENCHMARKS.md
- LICENSE
- CHANGELOG.md
- Automated tests
- GitHub Actions workflows
- Reproducible benchmark scripts
- GitHub release

## 12. Development Instructions

- Do not over-engineer the application.
- Do not introduce unnecessary abstraction layers.
- Do not implement unsupported Blood language features based on assumptions.
- Do not fabricate benchmark results.
- Do not leave placeholder implementations in production code.
- Do not sacrifice filesystem safety for performance.
- Verify every implementation milestone before merging.
- Maintain continuous development progress on GitHub.
- Make implementation decisions based on measurable performance.

Start by researching the Blood programming language and determining whether its current toolchain supports the required filesystem operations, concurrency, and terminal interaction.

Then create the GitHub repository and begin implementation.

The ultimate goal is to make BloodKill one of the fastest, safest, and most lightweight interactive dependency directory cleanup tools available.
