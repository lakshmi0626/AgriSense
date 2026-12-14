# Backend authorization test plan

Use isolated farmer, expert, and administrator test accounts.

- Anonymous requests cannot access protected resources.
- A farmer cannot read or modify another farmer's crop or diagnosis.
- An expert cannot access administrator-only operations.
- A farmer cannot call expert-only operations.
- Administrator endpoints reject all non-admin roles.
- Changing a role value in the client request does not grant privileges.

Record endpoint, role, expected status, actual status, and test result. Never use real user records or production credentials.