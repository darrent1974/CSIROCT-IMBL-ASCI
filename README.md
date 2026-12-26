# CSIROCT-IMBL-ASCI

Python helpers for preparing computed tomography (CT) scans from the Imaging and
Medical Beamline (IMBL) at the Australian Synchrotron, and for running CSIRO's
X-TRACT CT software on them.

Written in 2019 for use on the synchrotron's ASCI computing environment. It is
kept here for reference.

## What it does

- `convert_epics_to_xtract_hdf5` merges the separate flat, dark and sample HDF5
  files written by EPICS into one X-TRACT file. It can take every *n*th projection.
- `convert_xv_to_xtract_hdf5` splits an interleaved multi-time-point scan into one
  X-TRACT file per time point. It reads in blocks, so a scan can be larger than memory.
- The `run_XLICT...` and `run_XLICOR` functions call the X-TRACT programs. X-TRACT is
  not included and must be installed separately.

## Example

```python
import csiroct_imbl_asci as cia

cia.convert_xv_to_xtract_hdf5(
    'BG_BEFORE.hdf', 'DF_BEFORE.hdf', 'SAMPLE.hdf',
    'timepoint_', time_points=10)
```

This writes `timepoint_00.h5` to `timepoint_09.h5`. See `examples/` for notebooks.

## Tests

```
pip install h5py numpy pytest
pytest csiroct_imbl_asci
```

## Known issue in versions 0.1.7 and earlier

`convert_xv_to_xtract_hdf5` dropped the last projection of each time point in every
block it read, and could put projections in the wrong time point's file. Files made
with those versions should be converted again.

## Licence

GPL-3.0. See `LICENSE`.
