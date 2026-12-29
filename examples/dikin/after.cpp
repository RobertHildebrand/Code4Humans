// The slope is r/d and the fractional right side is f/d.
// Assume 0 < f < d and that twice d fits in an int.
int numerator(int r, int d, int f) {
    // Convert the signed C++ remainder to a residue in [0,d).
    int t = (r % d + d) % d;
    // Divide this numerator by f in the first case, or by d-f in the second.
    return t <= f ? t : d - t;
}
