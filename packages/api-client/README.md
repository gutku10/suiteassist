# API Client

Shared TypeScript HTTP client for SuiteAssist clients.

## Usage

```ts
import { createApiClient } from "@suiteassist/api-client";

const api = createApiClient({
  baseUrl: "http://localhost:8000",
  getUserId: () => "demo-user",
});
```

Talks only to the API Gateway.
