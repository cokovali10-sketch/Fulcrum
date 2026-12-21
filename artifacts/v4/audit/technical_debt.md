# Fulcrum V4 Technical Debt

1. `token_optimizer.py` only skeletonizes Python; needs structural compression profiles (`lossless`, `balanced`, `aggressive`) and multi-language support.
2. `scaffolder.py` lacks atomic `PatchEngine` with backup/rollback and unified diff preview.
3. `gamedev/mesh_tools.py` lacks `create_uv_sphere`, binary `export_glb()`, and `export_stl()`.
4. `gamedev/` lacks a lightweight `ECS` (Entity Component System) toolkit.
