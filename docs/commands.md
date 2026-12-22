# Repositories and checks

Use the working directories below as logical aliases. The plan does not assume any local checkout or a particular GitHub organization for new work. All shell examples run from the named project root. Install dependencies according to the pinned project documentation. Keep clean baselines and development branches separate. Record the actual commands and exit codes.

| Alias | Location | Boundary |
| --- | --- | --- |
| kit | Extracted package | Requirements, synthetic tests and evidence |
| cp | crosspoint-reader/crosspoint-reader downstream branch | Reader and board integrations |
| fur | MaxRink/furble working branch | Portable code and existing target regressions |
| android | Same Furble checkout | Reuse companion/android build and test support with a separate application identity |
| desk | Proposed x4c-publisher project | Desktop CLI and optional private publisher |
| lab | Proposed x4c-lab worktree | Simulator scenarios, integration tests, evidence |

## All changes

~~~sh
git status --short
git rev-parse HEAD
git submodule status --recursive
git diff --check
~~~

Compare revisions with spec/upstream.json. Do not reset a user worktree. If actively developed upstream has moved, record base and diffs and reproduce the locked tests before repinning. Track SPDX and attribution for every imported component. CrossPoint and Furble declare MIT licenses at the recorded snapshots. Review dependency and third-party file notices separately. Keep alternate licensed parsers in their native package or process where suitable and verify distribution requirements.

## CrossPoint

~~~sh
pio run -e x4c
pio run -e x4c-travel
~~~

The second environment is a W02 deliverable. Never substitute a flash target. Use the simulator host sample for the actual OS, choose SIMULATOR_DEVICE_X4_CLASSIC and all three supported panel variants, and store the exact command and names from that checkout. Do not assume the default simulator targets the Classic. Capture scripted WAIT and SHOT output only with synthetic data. For new portable C++ code use CMake and CTest under tests/travel with a host-only target created in W06.

~~~sh
cmake -S tests/travel -B build/travel
cmake --build build/travel
ctest --test-dir build/travel --output-on-failure
~~~

## Furble

For a clean, pinned checkout run the following from the kit. FURBLE must point at the source root. The checksum script is for a clean baseline only. Use the compile script again for the modified tree.

~~~sh
python3 scripts/verify_sources.py "$FURBLE"
sh scripts/check_furble.sh "$FURBLE"
~~~

Full checks from the Furble root, after following upstream dependency setup.

~~~sh
cmake -S tests/host -B build/host
cmake --build build/host --parallel 2
ctest --test-dir build/host --output-on-failure
pio run -e m5stick-s3
sh sim/build.sh
(cd companion/android && ./gradlew test)
~~~

Run the existing unmodified tests before adding cases. Do not update golden screenshots to hide a regression. The first three host programs can be run with only a C++17 compiler and the nine reviewed files. The full build requires the complete checkout. Recheck the relevant existing Android and Apple contract tests when touching companion behavior.

## Desktop, Android and lab

Use Python 3.10+ and unittest for the new publisher and lab harness unless an existing compatible project provides a different test runner. For each task add a failing test first. Then run the commands below from the publisher or lab root. Read the report for the number of cases. Zero tests is a failure even if the runner returned success.

~~~sh
python3 -m unittest discover -s tests -v
git diff --check
~~~

For W24 run the existing Furble Android tests plus the new module. The second command depends on registering the travel module first.

~~~sh
cd companion/android
./gradlew test
./gradlew :travel:testDebugUnitTest
~~~

Hardware-only steps require a recoverable spare, a named body and version, an authorized test venue or issuer sandbox where applicable. Log synthetic fixture ID, test run, build revision, board and panel, expected and actual output, elapsed time, power state, pass or fail, and rollback. Remove raw tickets, personal metadata, card data, private device identifiers and location before sharing. A newly proposed directory or build target should be created by its owner task, never reported as already present.

## Changes to execution order

Run W23 after W02. W33 can begin after W01. Use docs/interrail.md for W33, W34 and W38. Run the kit tests after each contract edit. For W35, W37 and W39 port tests/test_radio.py to the CTest suite, then test a real board. For W36 use Bleak in a dedicated environment with a pinned version validated on the test OS. Test both a fake and a real peer. Run python3 scripts/power.py fixtures/power-example.csv for an arithmetic smoke test. Never report example data as device measurements.
