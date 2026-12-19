# Plotting checks

## Missing map values

One missing weight used to turn every district's opacity into a missing value. A missing margin could also turn into a black district because the color conversion dropped the transparency channel. The map helpers now require finite weights and margins. Separate districts with no data before scaling and draw them as their own layer. Keep reported ties at zero.

The regression tests in [test_maps.py](tests/test_maps.py) cover missing and infinite inputs, ties and constant weights.
