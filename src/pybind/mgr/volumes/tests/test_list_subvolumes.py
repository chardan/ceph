import json

import pytest

from tests import mock  # noqa: F401 -- sets up ceph module mocks

from volumes.fs import volume
from volumes.fs.volume import VolumeClient


@pytest.mark.parametrize('group_name', [None, 'group'])
@pytest.mark.parametrize('filters, expected', [
    ({}, ['alpha', 'beta', 'βeta']),
    ({'filter': None}, ['alpha', 'beta', 'βeta']),
    ({'filter': ''}, ['alpha', 'beta', 'βeta']),
    ({'filter': 'alpha'}, ['alpha']),
    ({'filter': 'eta'}, ['beta', 'βeta']),
    ({'filter': 'missing'}, []),
])
def test_list_subvolumes_optional_filter(group_name, filters, expected):
    client = mock.Mock()

    with mock.patch.object(volume, 'open_volume') as open_volume, \
         mock.patch.object(volume, 'open_group') as open_group:
        fs_handle = open_volume.return_value.__enter__.return_value
        group = open_group.return_value.__enter__.return_value
        group.list_subvolumes.return_value = [name.encode('utf-8')
                                             for name in ['alpha', 'beta', 'βeta']]

        result, output, error = VolumeClient.list_subvolumes(
            client, vol_name='cephfs', group_name=group_name, **filters)

        assert result == 0
        assert error == ''
        assert json.loads(output) == [{'name': name} for name in expected]
        open_volume.assert_called_once_with(client, 'cephfs')
        open_group.assert_called_once_with(fs_handle, client.volspec, group_name)
