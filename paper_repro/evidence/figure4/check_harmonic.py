"""Check a necessary condition on the printed Top-1 metrics in VOR Figure 4a."""

from fractions import Fraction


# Precision, recall and F1 in ten-thousandths, in printed legend order.
LABELS = ("DHGCMDA", "w/o CL", "w/o HGCN", "w/o AVF", "w/o HGT", "w/o DV")
PANEL = {
    "v2.0": (
        (5642, 6341, 5970), (5421, 6087, 5732), (5318, 5943, 5614),
        (5489, 6185, 5821), (5187, 5812, 5483), (5063, 5689, 5361),
    ),
    "v3.2": (
        (6005, 5253, 5678), (5765, 5043, 5451), (5663, 4922, 5337),
        (5855, 5122, 5536), (5513, 4817, 5212), (5392, 4713, 5099),
    ),
}


def rounding_bounds(p, r, f):
    # Give the same-weight harmonic hypothesis every rounding benefit.
    p_max, r_max = (Fraction(2 * x + 1, 20000) for x in (p, r))
    f_min = Fraction(2 * f - 1, 20000)
    harmonic_max = 2 * p_max * r_max / (p_max + r_max)
    return f_min, harmonic_max


if __name__ == "__main__":
    print("dataset variant    F1_min   harmonic_max  min_excess  excluded")
    for dataset, rows in PANEL.items():
        for label, row in zip(LABELS, rows, strict=True):
            minimum, maximum = rounding_bounds(*row)
            gap = minimum - maximum
            print(f"{dataset}    {label:8s}   {float(minimum):.5f}   "
                  f"{float(maximum):.8f}   {float(gap):+.8f}   {gap > 0}")
