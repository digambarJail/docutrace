# Dependencies and Authentication

A dependency is a reusable component that a request handler needs, such as
a database session, configuration object, or authenticated user. Dependency
injection allows the framework to provide that component instead of requiring
each handler to construct it independently.

Authentication establishes who the caller is. Authorization determines what
that caller is allowed to do. These are separate checks: a logged-in user
may still lack permission to delete a particular resource.

A common request flow is:
1. Read credentials from the request.
2. Validate the credentials and identify the caller.
3. Apply authorization rules for the requested operation.
4. Execute the handler if the caller is permitted.

Reusable dependencies can centralize authentication logic, but sensitive
authorization decisions should still be explicit and testable.
