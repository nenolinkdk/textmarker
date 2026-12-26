# I.8B24E.7.2 Export Adapter

The first adapter slice is implemented as a fail-closed boundary from E.5 projections to a separate DOCX copy. It exports only positions whose resolver state is `RESOLVED`, preserves the source and records diagnostic-only outcomes for rejected positions.

Runtime GUI activation remains pending. The current slice still appends a numbered marker at paragraph level and does not yet provide the required exact run/character insertion or native structural comments. It must not be presented as the final runtime integration until those two conditions are verified.
