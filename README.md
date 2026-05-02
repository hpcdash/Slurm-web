# Slurm-web

## Overview

<img
  src="assets/logo/bitmaps/slurm-web_full_white_medium.png"
  alt="Slurm-web logo"
  align="right">

Slurm-web is an open source web dashboard for Slurm based HPC clusters.

[Slurm](https://slurm.schedmd.com/) is the world leading workload manager for
HPC clusters with all most advanced features to manage jobs and resources
efficiently with a powerful command-line interface (CLI).

Slurm-web provides a clear graphical user interface with views to track your
jobs, intuitive insights and advanced visualizations on top of Slurm to monitor
status of HPC supercomputers in your organization, in a web browser on all your
devices.

<p align="center">
<img
  src="assets/screenshots/assemblies/bitmaps/slurm-web_devices-medium.png"
  alt="Slurm-web on all devices"
  width="600px"
  style="margin: 0 auto;">
<p>

Many features in a reactive & responsive web UI:

* Dashboard with interactive charts of resources and jobs status
* Instant jobs filtering and sorting
* Live jobs status update
* Colored badges to visualize job status at a glance
* GPU resources utilization monitoring
* Advanced visualization of node status with racking topology
* Intuitive visualization of account tree, QOS and advanced reservations
* Dark mode support
* Multi-clusters support
* LDAP authentication (including Active Directory support)
* OpenID Connect (OIDC/SSO) authentication
* Advanced RBAC permissions management
* Transparent caching
* Integration with Prometheus to collect and chart timeseries metrics of Slurm

Get more details in
[Slurm-web advanced features overview](https://docs.rackslab.io/slurm-web/overview/overview.html).

<p align="center">
<img
  src="assets/screenshots/assemblies/bitmaps/slurm-web_dark_mode-tiny.png"
  alt="Slurm-web on all devices"
  width="500px"
  style="margin: 0 auto;">
<p>


## Quickstart

To install and start using Slurm-web in a few steps, follow the
[quickstart guide](https://docs.rackslab.io/slurm-web/install/quickstart.html)!
Packages are available for most Linux distributions for easy installation and
upgrade.

## Authentication

Slurm-web supports two authentication backends, configured via the
`authentication.method` setting in `gateway.ini`.

### LDAP / Active Directory

Set `method = ldap` (default) and provide your directory server connection
details under the `[ldap]` section. Active Directory is supported through
standard LDAP binds.

### OpenID Connect (OIDC / SSO)

Set `method = oidc` to delegate authentication to any
[OpenID Connect](https://openid.net/connect/) provider such as
[Dex](https://dexidp.io), [Keycloak](https://www.keycloak.org/),
[Okta](https://www.okta.com/), [Google](https://developers.google.com/identity),
or any other standards-compliant IdP.

The gateway performs the
[Authorization Code flow](https://openid.net/specs/openid-connect-core-1_0.html#CodeFlowAuth):

1. The browser calls `GET /api/login/oidc` — the gateway returns the provider
   authorization URL together with a CSRF state token.
2. The frontend redirects the user to the provider.
3. After successful authentication the provider redirects back to
   `/oidc/callback` with an authorization code.
4. The frontend posts the code and state to `POST /api/login/oidc/callback`.
5. The gateway validates the state, exchanges the code for tokens, fetches
   user claims from the userinfo endpoint, and issues a Slurm-web JWT.

**Required `[oidc]` settings in `gateway.ini`:**

| Setting | Description |
|---|---|
| `provider_url` | Base URL of the OIDC provider (discovery appended automatically) |
| `client_id` | OAuth2 client ID registered with the provider |
| `client_secret` | OAuth2 client secret |
| `redirect_uri` | Must match a URI registered with the provider; the frontend callback lives at `/oidc/callback` |

**Optional settings** (with their defaults):

| Setting | Default | Description |
|---|---|---|
| `scopes` | `openid profile email groups` | Scopes to request |
| `username_claim` | `sub` | Userinfo claim used as Slurm-web username |
| `fullname_claim` | `name` | Userinfo claim used as display name |
| `groups_claim` | `groups` | Userinfo claim providing group memberships for RBAC |
| `cacert` | *(system CAs)* | Path to a custom CA certificate for TLS validation |

A ready-to-use example configuration for Dex is available in
[`conf/examples/oidc-dex/`](conf/examples/oidc-dex/).

**Install the OIDC extra** (pulls in the `requests` library):

```sh
pip install "slurm-web[oidc]"
```

## Documentation

The [full documentation](https://docs.rackslab.io/slurm-web/) of Slurm-web is
available online with software architecture details, installation guide,
configuration references, troubleshooting guide, etc.

## Status

Slurm-web is considered stable and ready for production.

## Authors

Slurm-web is developed and maintained by [Rackslab](https://rackslab.io),
software editor of open source solutions designed to help HPC supercomputers
administration, operations and management.

## Support

Need help to deploy or setup Slurm-web? There are multiple ways to get technical
support.

### Community

Multiple community channels are available to ask questions:

* **Matrix Chat** [#slurm-web:talk.rackslab.io](https://matrix.to/#/#slurm-web:talk.rackslab.io):
  instant messaging for quick feedback and help.

> [!NOTE]
> A [Matrix account](https://matrix.org/docs/chat_basics/matrix-for-im/#creating-a-matrix-account)
> is required to access the chat room. It can be created in few steps on any
> Matrix network public provider such as [matrix.org](https://matrix.org) or
> [gitter.im](https://gitter.im/#apps).

* [**GitHub Discussions Q&A**](https://github.com/rackslab/slurm-web/discussions/categories/q-a):
  post your questions with more context and details for more in-depth answers.

This support is provided by the community with best-effort participation of
Rackslab team. Please mind that people might not be available to answer your
questions.

### Professional

[Rackslab](https://rackslab.io) offers commercial support to help organizations
secure their deployment of Slurm-web with service level agreement (SLA) and
minimal response time.

Our professional team has a unique expertise to offer a wide range of services
from assistance to setup the installation to the most advanced bug resolution.
[Contact us](https://rackslab.io/en/contact/) for more information.

## Development

Want to contribute? Documentation to deploy a development environment is
available in
[development README.md](https://github.com/rackslab/slurm-web/blob/main/dev/README.md)

## License

Slurm-web is distributed under the terms of the MIT license.
