# E.5 Finding Projection

E.5 adds a strict projection adapter for documented E.3 text findings and E.4 structural findings. Structural projections use green marker metadata and comments containing category, current/expected boundary IDs, operation and alignment ID. Uncertain diagnostics are filtered before projection and duplicate IDs fail closed.

The adapter is not yet connected to the legacy GUI/export path because the legacy exporter requires numeric DOCX paragraph/run anchors while the new model exposes stable structural IDs. Connecting those contracts without an explicit position resolver would violate Strict Finding Policy.
