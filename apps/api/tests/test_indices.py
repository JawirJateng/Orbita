from __future__ import annotations

import numpy as np

from app.domains.raster_analysis.indices import colorize, compute_index


def test_ndvi_known_values() -> None:
    red = np.array([[0.1, 0.4]], dtype="float64")
    nir = np.array([[0.5, 0.2]], dtype="float64")
    result = compute_index("ndvi", {"red": red, "nir": nir})
    expected = (nir - red) / (nir + red)
    values = result.array.filled(np.nan)
    assert np.allclose(values, expected)
    assert result.valid_pixels == 2
    assert result.statistics["max"] == float(np.max(expected))


def test_index_masks_zero_denominator() -> None:
    red = np.array([[0.0, 0.2]], dtype="float64")
    nir = np.array([[0.0, 0.6]], dtype="float64")
    result = compute_index("ndvi", {"red": red, "nir": nir})
    mask = np.ma.getmaskarray(result.array)
    assert mask[0, 0]
    assert not mask[0, 1]


def test_index_respects_supplied_valid_mask() -> None:
    red = np.array([[0.1, 0.1]], dtype="float64")
    nir = np.array([[0.5, 0.5]], dtype="float64")
    valid = {
        "red": np.array([[True, True]]),
        "nir": np.array([[False, True]]),
    }
    result = compute_index("ndvi", {"red": red, "nir": nir}, valid)
    assert result.valid_pixels == 1


def test_index_clips_normalized_difference() -> None:
    """Sign-mixed reflectances can still exceed 1 after the floor; the guard keeps them bounded."""
    red = np.array([[0.001]], dtype="float64")
    nir = np.array([[0.02]], dtype="float64")
    result = compute_index("ndvi", {"red": red, "nir": nir})
    assert result.array.filled(np.nan)[0, 0] <= 1.0


def test_index_masks_sub_floor_reflectance() -> None:
    """BOA offsets make dark pixels negative; they carry no signal and must be masked."""
    red = np.array([[0.1, -0.001]], dtype="float64")
    nir = np.array([[0.4, 0.002]], dtype="float64")
    result = compute_index("ndvi", {"red": red, "nir": nir})
    mask = np.ma.getmaskarray(result.array)
    assert not mask[0, 0]
    assert mask[0, 1]
    assert result.valid_pixels == 1


def test_index_masks_noisy_denominator() -> None:
    """A reflectance sum near zero inverts the ratio to ±1998; those pixels are dropped."""
    red = np.array([[0.004, 0.4]], dtype="float64")
    nir = np.array([[0.0005, 0.6]], dtype="float64")
    result = compute_index("ndvi", {"red": red, "nir": nir})
    mask = np.ma.getmaskarray(result.array)
    assert mask[0, 0]
    assert not mask[0, 1]


def test_savi_formula() -> None:
    red = np.array([[0.2]], dtype="float64")
    nir = np.array([[0.6]], dtype="float64")
    result = compute_index("savi", {"red": red, "nir": nir})
    expected = ((0.6 - 0.2) / (0.6 + 0.2 + 0.5)) * 1.5
    assert np.isclose(result.array.filled(np.nan)[0, 0], expected)


def test_colorize_alpha_follows_mask() -> None:
    red = np.array([[0.1, 0.0]], dtype="float64")
    nir = np.array([[0.5, 0.0]], dtype="float64")
    result = compute_index("ndvi", {"red": red, "nir": nir})
    rgba = colorize("ndvi", result)
    assert rgba.shape == (1, 2, 4)
    assert rgba[0, 0, 3] == 255
    assert rgba[0, 1, 3] == 0


def test_unsupported_index_raises() -> None:
    import pytest

    with pytest.raises(ValueError):
        compute_index("made_up", {})
