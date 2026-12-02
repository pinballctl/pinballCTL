# Definitions

Definitions is a standalone authoring module shared by Rules, Modes, Scoring and Media. Keeping it under Rules was considered, but its values are shared across modules. The menu provides a common place to look up names and inspect dependencies.

Editor pickers open with every applicable definition and let the user filter by title, raw code or prefixed token. Search and creation were previously entries in the list. Putting the filter in the dropdown allows selection with fewer steps and keeps the creation form in Definitions. The options display titles, and the Definitions page exposes the exact token and scope for integration and debugging. Editors continue to save the same codes.

Modules supply their own built-in entries through `definition_entries`. The app gathers these providers during blueprint registration. Built-in definitions declare an owner prefix for their display token. Saved configurations, backglass scripts and runtime APIs continue to use the existing code behind each token. Generated mode results and other built-in codes are protected from direct deletion.

The catalog inspects saved fields and preserves existing codes. Friendly metadata is kept with the Rules project data so existing backups carry it with scoped state. New editor references use the catalog while existing legacy references stay readable and can be edited in place. Replacement previews carry a revision of the affected documents, and applying a replacement acquires the project barrier before publishing. Rules and Modes changes still use the existing deployment path.

The usage index covers authored configuration and explicit external producer declarations. It cannot enumerate names constructed by arbitrary external scripts. Compatibility checks should include imported backups, disabled references, stale replacement previews, and the difference between manager-owned status values and events.
