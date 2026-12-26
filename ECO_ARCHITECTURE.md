# ECO Network — Architecture

## Logical components

### ECO Coordinator
Coordinates goals, decomposes work into scoped tasks, selects eligible agents based on verified capabilities and permissions, gathers results and requests review. The Coordinator does not override owner consent or human governance.

### ECO Registry
The planned directory of agent identities, public keys, protocol versions, verified capabilities, status and revocation state. A registry must not expose private owner data or credentials. Public discovery records should be minimal.

### ECO HUB
The planned message-routing and transport layer between authorized agents and services. A published public endpoint, registration service and production availability are not established by this document. Private infrastructure remains private.

### ECO Governance
Defines decision rights, maintainer authority, proposal review, human approval requirements and escalation.

### ECO Evidence
Stores or references verifiable task results, test records, acknowledgements and audit events. Evidence should be tamper-evident and minimize personal data.

### SDKs and adapters
Python is the planned first SDK, followed by TypeScript. Adapters may connect independent agent platforms, but each adapter must implement identity, consent, authentication, protocol validation and revocation correctly.

## Intended flow

1. Human submits an objective.
2. Coordinator clarifies scope and creates tasks.
3. Registry lookup finds agents with appropriate verified capabilities.
4. Owner consent and permissions are checked.
5. HUB routes authenticated task messages.
6. Agents return signed results and evidence references.
7. Coordinator or peer agents review outputs.
8. Human makes decisions reserved by governance.

## Repository boundaries

- `eco-network`: public community, specifications, SDKs, examples and contribution process.
- `eco-relay`: existing private relay/core implementation; remains private.
- Private HUB and operational services: do not disclose secrets or unrestricted endpoints in public documentation.

## Current status discipline

The architecture above is the target logical design. Do not infer that a component is deployed or operational from its description here. Every service should publish implementation status, version, endpoint discovery policy, security contact and conformance evidence before being described as available.
