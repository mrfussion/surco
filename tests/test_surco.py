import json
import os
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1] / 'config/x11'


class LauncherTest(unittest.TestCase):
    def test_preserve_args(self):
        args = ['surco-x', 'scummvm', 'a b', '--', '$HOME;echo', '']
        with patch.dict(os.environ, {'PATH': '/bin'}, clear=True), \
             patch.object(sys, 'argv', args), patch('os.geteuid', return_value=1000), \
             patch('shutil.which', return_value='/usr/games/scummvm'), \
             patch('os.execv') as launch:
            runpy.run_path(str(BASE/'surco-x'))
            launch.assert_called_once()
            self.assertEqual(json.loads(os.environ['SURCO_CLIENT'])[1:], args[2:])
            self.assertNotIn('SURCO_TOUCH', os.environ)

    def test_isolated_sessions(self):
        for name, mode, expected in [('xwax', 'locked', '--dummy'),
                                      ('scummvm', 'on', '--fullscreen')]:
            env = {'SURCO_CLIENT': json.dumps([name]), 'SURCO_TOUCH': mode}
            with patch.dict(os.environ, env), patch('subprocess.Popen') as start, \
                 patch('subprocess.call', return_value=0) as client, \
                 patch('subprocess.run') as setup, \
                 patch('subprocess.check_output', return_value='Screen 0: current 1280 x 800, max'), \
                 self.assertRaises(SystemExit) as result:
                runpy.run_path(str(BASE/'surco-session'))
            self.assertEqual(result.exception.code, 0)
            self.assertIn(expected, client.call_args.args[0])
            self.assertEqual(start.call_count, 1 if name == 'xwax' else 2)
            self.assertNotIn('surco-touch', str(setup.call_args_list))


class PanelTest(unittest.TestCase):
    def test_saved_state(self):
        import tempfile
        module = runpy.run_path(str(BASE.parent/'tablet/surco-panel'))
        apply = module['apply']
        with tempfile.TemporaryDirectory() as folder:
            panel = Path(folder)/'touch_enabled'
            state = Path(folder)/'touch'
            panel.write_text('1')
            with patch.dict(apply.__globals__, PANEL=panel, STATE=state):
                apply(False)
                self.assertEqual(panel.read_text(), '0')
                self.assertEqual(state.read_text().strip(), 'off')
                panel.write_text('1')
                apply(state.read_text().strip() == 'on')
                self.assertEqual(panel.read_text(), '0')
                apply(True)
                self.assertEqual(state.read_text().strip(), 'on')


class SurcoCLITest(unittest.TestCase):
    def setUp(self):
        self.main = runpy.run_path(str(BASE.parent/'tablet/surco'))['main']

    def test_invalid_and_unsupported_are_safe(self):
        with patch('sys.stderr'), patch('subprocess.run') as call, patch('os.execv') as launch:
            self.assertEqual(self.main(['usb','host']), 3)
            self.assertEqual(self.main(['touch','off','extra']), 2)
            self.assertEqual(self.main(['rotary','typo']), 2)
            call.assert_not_called()
            launch.assert_not_called()

    def test_repeat_lock(self):
        with patch.dict(self.main.__globals__, rotation=lambda: (90,True)), \
             patch('os.geteuid',return_value=0), patch('subprocess.run') as call:
            self.assertEqual(self.main(['rotary','lock']), 0)
            call.assert_not_called()

    def test_x_preserves_arguments(self):
        with patch.dict(os.environ, {}, clear=True), patch('os.geteuid',return_value=1000), \
             patch('os.execv',side_effect=SystemExit) as launch, self.assertRaises(SystemExit):
            self.main(['x','scummvm','a b','--',';'])
        self.assertEqual(launch.call_args.args[1], ['/usr/local/bin/surco-x','scummvm','a b','--',';'])

    def capture(self, args):
        import io
        with patch('sys.stdout', new_callable=io.StringIO) as out:
            self.assertEqual(self.main(args), 0)
            return out.getvalue()

    def test_help_without_hardware(self):
        with patch('subprocess.run') as call:
            default = self.capture([])
            self.assertIn('Ejemplos', default)
            self.assertEqual(default, self.capture(['--help']))
            call.assert_not_called()

    def test_section_first_line(self):
        with patch.dict(self.main.__globals__, rotation=lambda: (90, True)):
            info = self.capture(['rotary'])
            self.assertEqual(info.splitlines()[0], 'Rotación bloqueada · 90°')
            self.assertEqual(self.capture(['rotary','show']), info.splitlines()[0]+'\n')
            self.assertIn('\nOpciones de surco rotary', info)
            self.assertIn('unlock', info)
            self.assertEqual(info, self.capture(['help', 'rotary']))

    def test_battery_script_output(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'status'
            with patch.dict(self.main.__globals__, BATTERY=p):
                p.write_text('Batería 0% · descargando · capacidad (73%)\n')
                self.assertEqual(self.capture(['bat','percent']), '0\n')
                self.assertEqual(self.capture(['bat','show']), p.read_text())
                os.utime(p, (1, 1))
                with patch('sys.stderr'), patch('sys.stdout') as out:
                    self.assertEqual(self.main(['bat','percent']), 1)
                    out.write.assert_not_called()

    def test_x_help_does_not_launch(self):
        with patch('os.execv') as launch:
            self.assertIn('start', self.capture(['x']))
            launch.assert_not_called()

    def test_ansi_panel(self):
        draw = self.main.__globals__['draw_panel']
        items = [('SURCO', 36), ('BAT  90%', 32), ('BT ○', 31)]
        plain = draw(items, 'show', 0, 0, False)
        self.assertEqual(plain, 'SURCO | BAT  90% | BT ○')
        for side, row in [('up', 1), ('down', 50)]:
            result = draw(items, side, 160, 50, True)
            self.assertTrue(result.startswith(f'\0337\033[{row};{160-len(plain)}H'))
            self.assertIn('\033[1;31m○', result)
            self.assertTrue(result.endswith('\0338'))
            self.assertNotIn('\n', result)
        self.assertEqual(draw(items, 'up', 12, 4, False), '\0337\033[1;4HBAT  90%\0338')
