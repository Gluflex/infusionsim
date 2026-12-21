# Security

InfusionSim is a research simulator that runs on your own machine. It is not a medical device and must not be
connected to one.

## What listens on the network

Only `infusionsim view` opens a port. It starts a small HTTP server for the 3D view.

- It binds to `127.0.0.1` only, so other machines cannot reach it.
- It serves the files of the view and one endpoint that starts a new run. That endpoint accepts a setup name, a
  disturbance set name, a rate (0.5 to 1000 mL/h) and a seed. Names are checked against the lists in
  `src/infusionsim/data/setups.yaml`; anything else is refused. No file path and no code is accepted from the browser.
- It has no authentication. Do not put it behind a proxy that exposes it to a network.

Nothing else in the package opens a socket, and nothing sends data anywhere.

## Files it reads and writes

- Scenario and parameter files are YAML and are read with a safe loader.
- Outputs go to `out/` or to the path you give.
- The optional Dripito v3 firmware adapter (`src/infusionsim/adapters/dripito_v3.py`) loads a firmware DLL from
  the folder named in the environment variable `DRIPITO_V3_BENCH`. A DLL is native code: only point this variable
  at a folder you trust.

## Reporting a problem

Open an issue on the GitHub repository. If the problem should not be public, use the "Report a vulnerability"
button under the Security tab of the repository (private vulnerability reporting).
