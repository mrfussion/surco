import os
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

RADIO = Path(__file__).resolve().parents[1] / 'config/network/surco-radio'


class RadioTests(unittest.TestCase):
    def setUp(self):
        self.api = runpy.run_path(str(RADIO))
        self.state = self.api['connect'].__globals__

    def test_scan_columns(self):
        row = self.api['network_row']
        header = row('RED WI-FI', 'SEÑAL', 'ACCESO', 32)
        for name, signal in [('Café', '-8 dBm'), ('a' * 50, '-100 dBm')]:
            line = row(name, signal, 'WPA2', 32)
            self.assertEqual(len(line), len(header))
            self.assertEqual(line.index('WPA2'), header.index('ACCESO'))
            self.assertEqual(line.index('dBm') + 3, header.index('SEÑAL') + 5)

    def test_cancel_does_not_change_connection(self):
        with patch.dict(self.state, confirm=lambda _: False, request=self.fail):
            self.api['connect'](None, 'test')

    def test_ssh_is_read_only(self):
        with patch.dict(os.environ, SSH_CONNECTION='test'), patch.dict(self.state, message=lambda _: None):
            self.assertFalse(self.api['confirm']('connect'))

    def test_masked_radio_stays_off(self):
        messages = []
        with patch.object(Path, 'read_text', return_value='systemd.mask=bluetooth.service'), \
             patch.dict(self.state, message=messages.append), patch('subprocess.run') as run:
            self.api['bluetooth']()
            run.assert_not_called()
            self.assertIn('inactivo', messages[0])

    def test_network_setup_uses_hex(self):
        commands = []
        def request(cmd):
            commands.append(cmd)
            return '7' if cmd == 'ADD_NETWORK' else 'OK'
        with patch.dict(self.state, request=request):
            self.assertEqual('7', self.api['new_profile']('demo wifi', 'example-123'))
        self.assertIn('SET_NETWORK 7 ssid 64656d6f2077696669', commands)
        self.assertNotIn('example-123', str(commands))
        self.assertNotIn('SAVE_CONFIG', commands)

    def test_failed_association_requests_previous_network(self):
        calls = []
        with patch.dict(self.state, confirm=lambda _: True,
                        status=lambda: {'id':'1','wpa_state':'COMPLETED'},
                        profiles=lambda: [('1','original','[CURRENT]')],
                        dialog=lambda *args:'example-123', message=lambda _:None,
                        new_profile=lambda *args:'3', request=calls.append), patch('time.sleep'):
            self.api['connect'](None, 'test')
        self.assertIn('REMOVE_NETWORK 3', calls)
        self.assertIn('SELECT_NETWORK 1', calls)


class LeaseTest(unittest.TestCase):
    def test_dhcp_resolver(self):
        import tempfile
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            conf = Path(tmp) / 'resolv.conf'
            hook = RADIO.with_name('lease').read_text().replace('/etc/resolv.conf', str(conf))
            script = 'ip() { return 0; }\n' + hook
            def event(action, dns):
                env = dict(os.environ, interface='wlan0', ip='10.0.0.2', lease='120', dns=dns)
                subprocess.run(['sh', '-c', script, 'lease', action], check=True, env=env)
                return conf.read_text().splitlines()[1:]
            self.assertEqual(event('bound', '10.0.0.9 10.0.0.8 10.0.0.9'),
                             ['nameserver 10.0.0.9', 'nameserver 10.0.0.8'])
            self.assertEqual(event('renew', 'x 10.0.0.999 10.0.0.5'), ['nameserver 10.0.0.5'])
            self.assertEqual(event('renew', ''), [])
            self.assertEqual(event('deconfig', '10.0.0.9'), [])
