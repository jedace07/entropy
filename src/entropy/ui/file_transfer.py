"""Recover files dropped into the Flatpak through the file transfer portal.

Inside a sandbox, Qt asks the portal for the files behind a drop's transfer key.
When that request fails, as it does with Dolphin, Qt replaces the dropped URLs
with the bare key, so the drop has to retrieve the files itself.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

logger = logging.getLogger(__name__)

# Where a drop carries the portal's transfer key, readable from QML
TRANSFER_FORMAT = 'application/vnd.portal.filetransfer'

# The source ends the transfer once the drop returns, so the answer cannot wait long
RETRIEVE_TIMEOUT_MS = 5000


def retrieve_files(key: str) -> list[Path]:
    """Ask the document portal for the files behind a transfer key, or return none.

    Call this from the drop handler itself, the transfer is invalid afterwards.
    """
    if sys.platform != 'linux' or not key:
        return []

    # Only the Linux builds ship QtDBus, so the Windows and macOS packages never load it
    from PySide6.QtDBus import QDBus, QDBusConnection, QDBusMessage

    message = QDBusMessage.createMethodCall(
        'org.freedesktop.portal.Documents',
        '/org/freedesktop/portal/documents',
        'org.freedesktop.portal.FileTransfer',
        'RetrieveFiles',
    )
    message.setArguments([key, {}])
    reply = QDBusConnection.sessionBus().call(
        message, mode=QDBus.CallMode.Block, timeout=RETRIEVE_TIMEOUT_MS
    )

    if reply.type() == QDBusMessage.MessageType.ErrorMessage:
        logger.warning('Could not retrieve dropped files: %s', reply.errorMessage())
        return []

    paths: list[str] = reply.arguments()[0]
    return [Path(path) for path in paths]
