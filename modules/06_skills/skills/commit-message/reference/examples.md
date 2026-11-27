# Examples

Revert:
```
revert: "feat(auth): add SSO login"

This reverts commit 1a2b3c4 because SSO broke mobile sign-in.
```

Multi-scope - prefer splitting into two commits; if impossible omit the scope:
```
refactor: rename User.id to User.uid across api and web
```
