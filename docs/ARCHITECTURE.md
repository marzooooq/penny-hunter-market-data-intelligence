# Architecture

The package is intentionally provider-neutral and dependency-free.

- `quality.py`: deterministic validation and UTC timestamp parsing.
- `normalization.py`: minimal canonical quote representation.
- `capabilities.py`: explicit provider capability metadata. Missing declarations default to `unknown`.

Provider adapters, exchange-specific decoders, application APIs, persistence, scanning, scoring, and trading logic are intentionally out of scope.