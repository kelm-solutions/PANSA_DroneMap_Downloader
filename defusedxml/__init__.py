# defusedxml
#
# Copyright (c) 2013 by Christian Heimes <christian@python.org>
# Licensed to PSF under a Contributor Agreement.
# See https://www.python.org/psf/license for licensing details.
"""Defuse XML bomb denial of service vulnerabilities

NOTE: this is a trimmed-down vendored copy for this plugin. Upstream
defusedxml also ships a defuse_stdlib() helper that monkey-patches
xmlrpc, minidom, pulldom, sax, etc. This plugin only ever parses KML
via ElementTree.fromstring, so defuse_stdlib() (and the extra stdlib
submodules it would require vendoring, unused, just to reference them)
has been removed rather than kept as dead code.
"""
from .common import (
    DefusedXmlException,
    DTDForbidden,
    EntitiesForbidden,
    ExternalReferenceForbidden,
    NotSupportedError,
)


__version__ = "0.7.1"

__all__ = [
    "DefusedXmlException",
    "DTDForbidden",
    "EntitiesForbidden",
    "ExternalReferenceForbidden",
    "NotSupportedError",
]
