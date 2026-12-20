# Database Transactions

A transaction groups database operations into a unit that should succeed or
fail as a whole. The ACID properties describe important transaction
guarantees:

- Atomicity: all operations in the transaction take effect, or none do.
- Consistency: constraints and invariants remain satisfied.
- Isolation: concurrent transactions are protected from certain forms of
  interference, according to the chosen isolation level.
- Durability: committed changes survive failures covered by the database's
  durability guarantees.

Consider transferring money between two accounts. The debit and credit must
not be committed independently. If the credit fails after the debit succeeds,
the transaction should roll back so the account balances are not left in an
inconsistent state.

Transactions do not automatically make every application workflow atomic.
External actions such as sending an email or calling another service usually
need separate reliability patterns.
