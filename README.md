# CVM SDK integration

[Download Studio](https://github.com/CVMStudioLabs/cvm/releases) for normal use.
This repository verifies one development combination of seven public components.
The [core repository](https://github.com/CVMStudioLabs/cvm) holds the linker,
common tools, runtime, platform packages and offline source bundle.

## Qualify a candidate on Linux

Install Git, a C compiler, CMake 3.20 or later, Python 3 with Tk, Xvfb and xauth.
Use a clean environment. Qualification builds and runs code from the pinned
repositories. Review the revisions before running an unfamiliar manifest.

```sh
xvfb-run -a python3 qualify.py --install "$PWD/build/Test SDK"
```

Omit --install for a disposable installation. Use --local .. to fetch
from sibling Git repositories instead of GitHub. Local edits are ignored.
A failed test after installation can leave an unqualified prefix. Always
choose a new destination. Nothing is published.

## Updating the pins

1. Land the component change and update its matching bundled files in cvm.
2. Set the full commit IDs in components.json in one reviewable change.
3. Run qualification. It compares every source file in cvm-c, cvm-basic
   and cvm-studio against the offline bundle, runs CTest, installs the SDK,
   rebuilds both languages independently and tests the Studio client.
   It exercises the example collection, then installs, copies and runs
   the board and device projects in simulation.
4. Review the separate platform checks in cvm before tagging any release.

This is a snapshot check. It does not follow branch tips or modify a
component checkout. For an incompatible experiment, maintain a separate
manifest and review the origin and compatibility policy before switching.
