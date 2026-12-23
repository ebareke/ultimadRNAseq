#!/usr/bin/env python3
"""Run `blue-crab p2s` with workarounds for the Bioconda blue-crab 0.6.0 build.

That build cannot convert any POD5 file, for two reasons:

1. Arrow returns the POD5 signal column as an extension array (`minknow.vbz`).
   pod5 expects the plain storage type, takes the data for uncompressed and fails
   with "'ExtensionScalar' object has no attribute ...". The reader is handed the
   storage array instead; the signal itself is unchanged.
2. blue-crab writes metadata fields the bundled pyslow5 does not know, which ends
   in "'NoneType' object is not iterable". Those fields are left out. f5c and
   nanopolish do not read them.
"""
import sys

import blue_crab.blue_crab as blue_crab
import pod5.reader as reader
import pyarrow as pa

UNSUPPORTED_FIELDS = ("expected_open_pore_level", "selected_read_level")


class StorageSignal(reader.Signal):
    """pod5's Signal tuple, holding plain storage instead of extension arrays."""

    __slots__ = ()

    def __new__(cls, signal, samples):
        if isinstance(signal, pa.ExtensionArray):
            signal = signal.storage
        return super().__new__(cls, signal, samples)


def is_vbz_compressed(self):
    """As in pod5, but looks through the extension type to its storage type."""
    kind = self.signal_table.schema.field("signal").type
    return getattr(kind, "storage_type", kind).equals(pa.large_binary())


_process = blue_crab.process_pod52slow5


def process_without_unsupported(*args, **kwargs):
    record, aux = _process(*args, **kwargs)
    for name in UNSUPPORTED_FIELDS:
        aux.pop(name, None)
    return record, aux


reader.Signal = StorageSignal
reader.Reader.is_vbz_compressed = property(is_vbz_compressed)
blue_crab.process_pod52slow5 = process_without_unsupported

if __name__ == "__main__":
    print("pod5_to_blow5: omitting metadata fields " + ", ".join(UNSUPPORTED_FIELDS), file=sys.stderr)
    sys.argv = ["blue-crab", "p2s", *sys.argv[1:]]
    blue_crab.main()
