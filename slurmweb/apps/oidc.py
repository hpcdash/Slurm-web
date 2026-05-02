# Copyright (c) 2023 Rackslab
#
# This file is part of Slurm-web.
#
# SPDX-License-Identifier: MIT

import logging
from urllib.parse import urlencode

import requests

from rfl.authentication.user import AuthenticatedUser

logger = logging.getLogger(__name__)


class OIDCAuthenticationError(Exception):
    pass


class OIDCAuthentifier:
    def __init__(
        self,
        provider_url,
        client_id,
        client_secret,
        redirect_uri,
        scopes=None,
        username_claim="sub",
        fullname_claim="name",
        groups_claim="groups",
        cacert=None,
    ):
        self.provider_url = str(provider_url).rstrip("/")
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = str(redirect_uri)
        self.scopes = scopes or ["openid", "profile", "email", "groups"]
        self.username_claim = username_claim
        self.fullname_claim = fullname_claim
        self.groups_claim = groups_claim
        self._verify = str(cacert) if cacert else True
        self._discovery = None

    def _discover(self):
        """Fetch and cache the OIDC provider discovery document."""
        if self._discovery is not None:
            return self._discovery
        url = f"{self.provider_url}/.well-known/openid-configuration"
        try:
            response = requests.get(url, verify=self._verify, timeout=10)
            response.raise_for_status()
            self._discovery = response.json()
        except requests.RequestException as err:
            raise OIDCAuthenticationError(
                f"Unable to discover OIDC provider at {url}: {err}"
            )
        logger.debug("Discovered OIDC endpoints from %s", url)
        return self._discovery

    def authorization_url(self, state):
        """Build the authorization URL to redirect the user to."""
        discovery = self._discover()
        params = {
            "response_type": "code",
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": " ".join(self.scopes),
            "state": state,
        }
        return f"{discovery['authorization_endpoint']}?{urlencode(params)}"

    def _exchange_code(self, code):
        """Exchange an authorization code for tokens."""
        discovery = self._discover()
        try:
            response = requests.post(
                discovery["token_endpoint"],
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": self.redirect_uri,
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                },
                verify=self._verify,
                timeout=10,
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as err:
            raise OIDCAuthenticationError(f"Token exchange failed: {err}")

    def _userinfo(self, access_token):
        """Fetch user claims from the userinfo endpoint."""
        discovery = self._discover()
        try:
            response = requests.get(
                discovery["userinfo_endpoint"],
                headers={"Authorization": f"Bearer {access_token}"},
                verify=self._verify,
                timeout=10,
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as err:
            raise OIDCAuthenticationError(f"Userinfo request failed: {err}")

    def authenticate(self, code):
        """Exchange authorization code for an AuthenticatedUser."""
        tokens = self._exchange_code(code)
        access_token = tokens.get("access_token")
        if not access_token:
            raise OIDCAuthenticationError("No access_token in token response")

        claims = self._userinfo(access_token)

        username = claims.get(self.username_claim)
        if not username:
            raise OIDCAuthenticationError(
                f"Username claim '{self.username_claim}' not found in userinfo"
            )

        fullname = claims.get(self.fullname_claim, username)
        groups = claims.get(self.groups_claim, [])
        if isinstance(groups, str):
            groups = [groups]

        logger.debug(
            "OIDC user authenticated: login=%s fullname=%s groups=%s",
            username,
            fullname,
            groups,
        )
        return AuthenticatedUser(login=username, fullname=fullname, groups=groups)
