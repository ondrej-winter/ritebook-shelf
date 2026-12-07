# Open audit findings

- [ ] **Refresh `ritebook.lock` at the next release.** The lock verifies against its recorded revision, `ec5ba4c47277`, but 32 of 33 selected mirrors now differ from their locked digests. After publishing the repaired skills, refresh the registered shelf index and sync the declared skills. Close this item when `make check-ritebook-state` passes with zero differing installed trees. [Release workflow](README.md#maintenance-workflow)
