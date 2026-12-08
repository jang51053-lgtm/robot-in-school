"""Runs every mission's sample code through the app's own grader under CPython.

The bridges extracted from the page are plain Python, so Pyodide is not needed.
A mission is healthy when its bundled sample code is graded as a pass.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent / 'extracted'
MISSIONS = json.loads((HERE / 'missions.json').read_text())
GRID_BRIDGE = (HERE / 'grid_bridge.py').read_text()
LAB_BRIDGE = (HERE / 'lab_bridge.py').read_text()
PILOT_SESSION = (HERE / 'pilot_session.py').read_text()


def run_grid(mission, source):
    scope = {
        'SOURCE': source,
        'START_X': mission['robot'][0],
        'START_Y': mission['robot'][1],
        'START_D': mission['robot'][2],
        'CRATES': mission['crates'],
        'WALLS': mission['walls'],
        'ERROR': '',
        'SCHOOL_SPEC': json.dumps(mission),
        'DEVELOPER_RUN': False,
    }
    exec(compile(GRID_BRIDGE, '<grid_bridge>', 'exec'), scope)
    return {
        'passed': json.loads(scope['GRID_PASSED']),
        'error': scope['ERROR'],
        'output': scope['OUTPUT'],
    }


def run_motor(mission, source):
    scope = {
        'SOURCE': source,
        'SCHOOL_SPEC': json.dumps(mission),
        'LAB_MODULES': json.dumps(mission.get('moduleUnlock', [])),
        'DEVELOPER_RUN': False,
    }
    exec(compile(LAB_BRIDGE, '<lab_bridge>', 'exec'), scope)
    result = json.loads(scope['LAB_RESULT'])
    return {
        'passed': result['passed'],
        'error': result['error'],
        'output': result['output'],
        'frames': len(result['frames']),
        'variantFailed': result.get('variantFailed', False),
    }


def run_pilot(mission, source):
    """Makes buttons from the sample code, then presses them as listed in pilotDemo."""
    scope = {'DEVELOPER_RUN': False}
    exec(compile(PILOT_SESSION, '<pilot_session>', 'exec'), scope)
    made = json.loads(scope['_mission_define'](source, json.dumps(mission), json.dumps(mission.get('moduleUnlock', []))))
    if made['error']:
        return {'passed': False, 'error': made['error'], 'output': ''}
    passed, error = False, ''
    # A step is a button name, or [name, seconds held] for buttons that take the time held.
    for step in mission['pilotDemo']:
        name, held = (step, 1) if isinstance(step, str) else step
        if name not in made['names']:
            return {'passed': False, 'error': f'button not made: {name}', 'output': ''}
        result = json.loads(scope['_mission_press'](name, held))
        error = error or result['error']
        passed = passed or result['passed']
    return {'passed': passed, 'error': error, 'output': ''}


def main():
    only = {int(value) for value in sys.argv[1:] if value.isdigit()}
    failures = []
    for mission in MISSIONS:
        if only and mission['id'] not in only:
            continue
        source = mission['code']
        runner = run_grid if mission['mode'] == 'grid' else run_pilot if mission.get('pilotDemo') else run_motor
        try:
            result = runner(mission, source)
        except Exception as exc:  # noqa: BLE001 - harness reports, never crashes
            print(f"{mission['id']:>3}  HARNESS  {type(exc).__name__}: {exc}")
            failures.append(mission['id'])
            continue
        mark = 'pass' if result['passed'] else 'FAIL'
        if not result['passed']:
            failures.append(mission['id'])
        detail = ''
        if result['error']:
            detail = '  error=' + result['error']
        elif not result['passed']:
            detail = '  goal=' + mission['goalSpec'].replace('`', '')[:70]
        print(f"{mission['id']:>3}  {mission['mode']:<5} {mark}{detail}")
    print()
    print(f'{len(MISSIONS) - len(failures)} / {len(MISSIONS)} missions pass with their sample code')
    if failures:
        print('failing ids:', failures)
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
