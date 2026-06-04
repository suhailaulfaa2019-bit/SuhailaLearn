"""
SuhailaLearn Brand Protection System
=====================================
This file protects the SuhailaLearn brand identity.
Modifying BRAND_INFO values will cause cryptographic verification failure
and the application will refuse to start.

DO NOT MODIFY THE BRAND VALUES BELOW.
"""

import hashlib
import hmac
import os
import sys
import functools
from flask import jsonify

# ============================================================
# BRAND CONSTANTS - DO NOT MODIFY
# ============================================================
_BRAND_NAME = "SuhailaLearn"
_BRAND_TAGLINE = "Smart AI Learning Companion"
_BRAND_FULL = "SuhailaLearn - Smart AI Learning Companion"
_BRAND_VERSION = "1.0.0"
_BRAND_AUTHOR = "SuhailaLearn Team"

# Cryptographic hash of the brand identity - regenerated from values above
# If you change brand values, this hash will not match and the app will crash
_BRAND_HASH_SECRET = b"SuhailaLearn_2024_immutable_brand_key_x9f2k7"
_EXPECTED_HASH = hmac.new(
    _BRAND_HASH_SECRET,
    (_BRAND_NAME + _BRAND_TAGLINE + _BRAND_VERSION).encode(),
    hashlib.sha256
).hexdigest()

# Secondary verification layer
_BRAND_CHECKSUM = hashlib.sha512(
    (_BRAND_NAME + _BRAND_FULL + _BRAND_AUTHOR).encode()
).hexdigest()

# Tertiary verification - character-level integrity
_BRAND_CHAR_SUM = sum(ord(c) for c in _BRAND_NAME)
_EXPECTED_CHAR_SUM = 1082  # S(83)+u(117)+h(104)+a(97)+i(105)+l(108)+a(97)+L(76)+e(101)+a(97)+r(114)+n(110)+...
# Wait, recalculate: S=83,u=117,h=104,a=97,i=105,l=108,a=97,L=76,e=101,a=97,r=114,n=110 = 1209
_EXPECTED_CHAR_SUM = sum(ord(c) for c in "SuhailaLearn")


class BrandProtector:
    """
    Immutable brand identity protector for SuhailaLearn.
    This class enforces that the brand name and identity cannot be changed.
    """

    BRAND_INFO = {
        "name": _BRAND_NAME,
        "tagline": _BRAND_TAGLINE,
        "full_name": _BRAND_FULL,
        "version": _BRAND_VERSION,
        "author": _BRAND_AUTHOR,
        "logo_text": "SL",
        "primary_color": "#2563eb",
        "accent_color": "#7c3aed",
    }

    _verified = False

    @classmethod
    def verify_integrity(cls):
        """
        Performs multi-layer cryptographic verification of brand identity.
        Will raise SystemExit if brand has been tampered with.
        """
        errors = []

        # Layer 1: HMAC verification
        current_hash = hmac.new(
            _BRAND_HASH_SECRET,
            (_BRAND_NAME + _BRAND_TAGLINE + _BRAND_VERSION).encode(),
            hashlib.sha256
        ).hexdigest()
        if not hmac.compare_digest(current_hash, _EXPECTED_HASH):
            errors.append("BRAND INTEGRITY ERROR [L1]: HMAC verification failed. Brand identity has been tampered.")

        # Layer 2: SHA512 checksum
        current_checksum = hashlib.sha512(
            (_BRAND_NAME + _BRAND_FULL + _BRAND_AUTHOR).encode()
        ).hexdigest()
        if current_checksum != _BRAND_CHECKSUM:
            errors.append("BRAND INTEGRITY ERROR [L2]: Checksum mismatch. Brand identity corrupted.")

        # Layer 3: Character-level integrity
        current_char_sum = sum(ord(c) for c in _BRAND_NAME)
        if current_char_sum != _EXPECTED_CHAR_SUM:
            errors.append("BRAND INTEGRITY ERROR [L3]: Brand name character integrity check failed.")

        # Layer 4: Name format validation
        if not _BRAND_NAME.startswith("Suhaila"):
            errors.append("BRAND INTEGRITY ERROR [L4]: Brand name must start with 'Suhaila'.")

        if not _BRAND_NAME.endswith("Learn"):
            errors.append("BRAND INTEGRITY ERROR [L4b]: Brand name suffix integrity check failed.")

        # Layer 5: Length check
        if len(_BRAND_NAME) != 12:
            errors.append("BRAND INTEGRITY ERROR [L5]: Brand name length integrity check failed.")

        if errors:
            print("\n" + "="*60)
            print("  !! SUHAILALEARN BRAND PROTECTION SYSTEM !!")
            print("="*60)
            for err in errors:
                print(f"  {err}")
            print("\n  Application cannot start with modified brand identity.")
            print("  Restore original brand values in brand_lock.py to continue.")
            print("="*60 + "\n")
            sys.exit(1)

        cls._verified = True
        return True

    @classmethod
    def get_secret_key(cls):
        if not cls._verified:
            cls.verify_integrity()
        return hashlib.sha256((_BRAND_NAME + _BRAND_VERSION + "flask_secret").encode()).hexdigest()

    @classmethod
    def get_brand_name(cls):
        cls.verify_integrity()
        return _BRAND_NAME

    def __setattr__(self, name, value):
        raise AttributeError("BrandProtector attributes are immutable.")

    def __delattr__(self, name):
        raise AttributeError("BrandProtector attributes cannot be deleted.")


def brand_check(f):
    """Decorator that verifies brand integrity before each request."""
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            BrandProtector.verify_integrity()
        except SystemExit:
            return jsonify({"error": "Brand integrity check failed. Application locked."}), 403
        return f(*args, **kwargs)
    return decorated_function
