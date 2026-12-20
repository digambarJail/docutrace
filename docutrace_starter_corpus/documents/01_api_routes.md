# API Routes and Path Parameters

A web API maps HTTP requests to application functions. In a route such as
`GET /products/{product_id}`, the value inside braces is a path parameter.
For a request to `/products/42`, the parameter value is `42`.

Path parameters identify a resource as part of the URL. They are generally
required because the route cannot be matched without them. An application
may declare a parameter as an integer; the framework then converts and
validates the incoming value before calling the handler.

A query parameter appears after `?`, such as `/products?category=books`.
Query parameters commonly express filtering, sorting, pagination, or optional
controls. A path parameter identifies which resource or route is addressed;
a query parameter usually modifies how the result is selected.

If an integer path parameter receives a non-numeric value, request validation
should reject it rather than passing an invalid integer to application logic.
