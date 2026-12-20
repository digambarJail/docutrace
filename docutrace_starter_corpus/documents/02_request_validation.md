# Request Bodies and Validation

A request body carries data sent by a client, commonly when creating or
updating a resource. JSON is a frequent format for API request bodies.

A request schema describes the expected fields and their types. Validation
checks whether incoming data conforms to that schema. For example, a product
creation schema might require a non-empty name and a positive price.

Validation should happen at the API boundary. This prevents malformed input
from spreading into business logic and gives clients a consistent error
response. Validation does not replace business rules: a syntactically valid
request may still be rejected because a product name is already in use.

A useful distinction is:
- Parsing turns the request representation into data the application can use.
- Validation checks that the parsed data has the required shape and values.
- Business logic decides whether the operation is allowed in the current
  application state.
