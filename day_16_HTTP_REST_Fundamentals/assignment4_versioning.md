
# Assignment 4 - Versioning and Breaking Changes

## 1. Classifying API Changes

| Change | Classification | Justification |
|---|---|---|
| (a) Add optional publisher field | NONBREAKING | Existing clients can ignore the additional optional field. |
| (b) Rename title to book_title | BREAKING | Existing clients expecting the title field will stop working. |
| (c) Add GET /api/v1/books/{id}/reviews | NONBREAKING | A new endpoint does not affect existing endpoints. |
| (d) Change available from boolean to string enum | BREAKING | Existing clients expecting boolean values may fail when receiving strings. |

## 2. Version 2 URLs and Deprecation Plan

### Breaking Change 1: Rename title to book_title

New endpoint:

GET /api/v2/books/{id}

### Breaking Change 2: Change available to string enum

New endpoint:

GET /api/v2/books/{id}

### Deprecation Plan for v1

1. Keep /api/v1/ running for six months after announcing its deprecation, allowing existing clients to migrate.
2. Communicate the deprecation date, migration guide, and v2 changes through release notes, email notifications, and API documentation. Shut down v1 only after the announced period and migration support.

## 3. Why Start with /api/v1/?

Our Flask REST API should start with /api/v1/ to establish a clear versioning structure from the beginning. Versioning helps us introduce future breaking changes without affecting existing clients. It also allows multiple API versions to run independently during migration. Even though we do not currently plan a v2, starting with v1 makes the API easier to maintain, scale, and evolve in the future.

