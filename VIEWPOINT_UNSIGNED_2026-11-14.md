# Viewpoint local unsigned approval

At the user's request, removed only the live Viewpoint.jar.zbs signature sidecar. ZombieBuddy now takes its existing unsigned-mod approval path for Viewpoint. The exact installed JAR SHA256 remains approved: `d1c95a9af369aba499fe3d7fe721275bc928c944bd8288ed2da58af3ea801e32`. JAR bytes, other mods, author keys and global verification policy were unchanged.

Rollback files (signature and approval configuration): `.runtime/viewpoint-unsigned-20261114-083245/`. Copied signature bytes were verified before removal. No saves were changed or backed up. Restore the sidecar next to Viewpoint.jar to undo. A future Viewpoint update may restore its signature sidecar.

Validation: signature absent, JAR checksum unchanged, exact JAR approval present. A full game restart is required; the running game was not controlled.
