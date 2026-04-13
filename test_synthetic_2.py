"""Regression tests for non-standard float constant handling in simplejson.

These tests verify that NaN, Infinity, and -Infinity are correctly rejected
when the decoder is not explicitly configured to allow them (the default).
"""
import math
import simplejson as json


class TestNonStandardFloatRejection:
    """Verify that NaN/Infinity literals are rejected by default."""

    def test_nan_rejected_by_default(self):
        """Parsing 'NaN' without allow_nan should raise ValueError."""
        try:
            result = json.loads('NaN')
            raise AssertionError(
                "Expected ValueError for 'NaN', got %r" % (result,))
        except ValueError:
            pass

    def test_infinity_rejected_by_default(self):
        """Parsing 'Infinity' without allow_nan should raise ValueError."""
        try:
            result = json.loads('Infinity')
            raise AssertionError(
                "Expected ValueError for 'Infinity', got %r" % (result,))
        except ValueError:
            pass

    def test_neg_infinity_rejected_by_default(self):
        """Parsing '-Infinity' without allow_nan should raise ValueError."""
        try:
            result = json.loads('-Infinity')
            raise AssertionError(
                "Expected ValueError for '-Infinity', got %r" % (result,))
        except ValueError:
            pass

    def test_nan_rejected_with_explicit_false(self):
        """Parsing 'NaN' with allow_nan=False should raise ValueError."""
        try:
            result = json.loads('NaN', allow_nan=False)
            raise AssertionError(
                "Expected ValueError for 'NaN' with allow_nan=False, got %r"
                % (result,))
        except ValueError:
            pass

    def test_infinity_rejected_with_explicit_false(self):
        """Parsing 'Infinity' with allow_nan=False should raise ValueError."""
        try:
            result = json.loads('Infinity', allow_nan=False)
            raise AssertionError(
                "Expected ValueError for 'Infinity' with allow_nan=False, "
                "got %r" % (result,))
        except ValueError:
            pass

    def test_neg_infinity_rejected_with_explicit_false(self):
        """Parsing '-Infinity' with allow_nan=False should raise ValueError."""
        try:
            result = json.loads('-Infinity', allow_nan=False)
            raise AssertionError(
                "Expected ValueError for '-Infinity' with allow_nan=False, "
                "got %r" % (result,))
        except ValueError:
            pass

    def test_nan_allowed_when_enabled(self):
        """Parsing 'NaN' with allow_nan=True should succeed."""
        result = json.loads('NaN', allow_nan=True)
        assert math.isnan(result), "Expected NaN, got %r" % (result,)

    def test_infinity_allowed_when_enabled(self):
        """Parsing 'Infinity' with allow_nan=True should succeed."""
        result = json.loads('Infinity', allow_nan=True)
        assert result == float('inf'), "Expected inf, got %r" % (result,)

    def test_neg_infinity_allowed_when_enabled(self):
        """Parsing '-Infinity' with allow_nan=True should succeed."""
        result = json.loads('-Infinity', allow_nan=True)
        assert result == float('-inf'), "Expected -inf, got %r" % (result,)

    def test_default_decoder_rejects_nan(self):
        """A fresh default JSONDecoder should reject NaN."""
        dec = json.JSONDecoder()
        try:
            result = dec.decode('NaN')
            raise AssertionError(
                "Default JSONDecoder should reject 'NaN', got %r" % (result,))
        except ValueError:
            pass

    def test_default_decoder_rejects_infinity(self):
        """A fresh default JSONDecoder should reject Infinity."""
        dec = json.JSONDecoder()
        try:
            result = dec.decode('Infinity')
            raise AssertionError(
                "Default JSONDecoder should reject 'Infinity', got %r"
                % (result,))
        except ValueError:
            pass

    def test_nan_in_object_rejected_by_default(self):
        """NaN as a value inside a JSON object should be rejected by default."""
        try:
            result = json.loads('{"value": NaN}')
            raise AssertionError(
                "Expected ValueError for NaN in object, got %r" % (result,))
        except ValueError:
            pass

    def test_infinity_in_array_rejected_by_default(self):
        """Infinity in a JSON array should be rejected by default."""
        try:
            result = json.loads('[1, Infinity, 3]')
            raise AssertionError(
                "Expected ValueError for Infinity in array, got %r"
                % (result,))
        except ValueError:
            pass
