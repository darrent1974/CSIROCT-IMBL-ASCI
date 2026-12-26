import os.path
import h5py
import numpy as np
import csiroct_imbl_asci.convert as convert
import csiroct_imbl_asci.xtract as xtract
import pytest


def write_epics(filename, values):
    """Write one 2 x 3 projection per value, filled with that value"""
    arr = np.asarray(values, dtype=np.uint16)
    data = np.broadcast_to(arr[:, None, None], (arr.size, 2, 3))

    with h5py.File(filename, 'w') as f_epics:
        f_epics.create_dataset(convert.h5_dataset_epics, data=data)


@pytest.mark.parametrize('num_proj, time_points', [
    (12, 1),
    (12, 3),
    (24, 3),
    (20, 2),
    (23, 3),   # two left over projections, which are truncated
    (30, 11),  # zero padded output filenames
])
@pytest.mark.parametrize('groups_in_buffer', [0.5, 1, 1.5, 2, 3, 1000])
def test_every_projection_reaches_its_time_point(
        tmp_path, num_proj, time_points, groups_in_buffer):
    file_flat = os.path.join(tmp_path, 'flat.h5')
    file_dark = os.path.join(tmp_path, 'dark.h5')
    file_sample = os.path.join(tmp_path, 'sample.h5')
    prefix = os.path.join(tmp_path, 'out_')

    write_epics(file_flat, [500, 501])
    write_epics(file_dark, [600])
    # Start at 1 so that a projection that was never written (0) shows up
    values = np.arange(1, num_proj + 1)
    write_epics(file_sample, values)

    # Choose the buffer size so that reads are split into partitions
    group_bytes = 2 * 3 * np.dtype(np.uint16).itemsize * time_points
    read_buffer_gb = groups_in_buffer * group_bytes / 1024 ** 3

    assert convert.convert_xv_to_xtract_hdf5(
        file_flat, file_dark, file_sample, prefix,
        time_points, read_buffer_gb) == time_points

    used = num_proj - num_proj % time_points
    pad = len(str(time_points))

    for i in range(time_points):
        filename = prefix + str(i).zfill(pad) + convert.h5_extension

        with h5py.File(filename, 'r') as f_out:
            proj = f_out[xtract.h5_dataset_xtract_projections][:]
            expected = values[:used][i::time_points]
            assert proj.shape == (used // time_points, 2, 3)
            assert (proj == expected[:, None, None]).all()
            assert f_out[xtract.h5_dataset_xtract_flats].shape[0] == 2
            assert f_out[xtract.h5_dataset_xtract_darks].shape[0] == 1
