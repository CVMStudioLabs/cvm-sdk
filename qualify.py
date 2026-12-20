"""Build an exact set of public CVM components and test the installed bundle."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

COMPONENTS = ('cvm', 'cvm-c', 'cvm-basic', 'cvm-studio', 'cvm-examples',
              'cvm-boards', 'cvm-devices')


def run(*args):
    subprocess.run(args, check=True)


def pins():
    data = json.loads(Path(__file__).with_name('components.json').read_text())
    if set(data) != set(COMPONENTS) or not all(
            isinstance(ref, str) and re.fullmatch('[0-9a-f]{40}', ref)
            for ref in data.values()):
        raise ValueError('Expected one full Git commit per component')
    return data


def checkout(root, local):
    """Only fetch pinned commits into disposable repositories."""
    for name, ref in pins().items():
        dest = root/name
        source = local/name if local else f'https://github.com/CVMStudioLabs/{name}.git'
        run('git', 'init', '-q', dest)
        run('git', '-C', dest, 'fetch', '-q', '--depth=1', source, ref)
        run('git', '-C', dest, 'checkout', '-q', '--detach', ref)


def compare(root):
    """Every component source file must have a byte-identical bundled copy."""
    for name in ('cvm-c', 'cvm-basic', 'cvm-studio'):
        files = list((root/name/'src').rglob('*'))
        if not any(p.is_file() for p in files):
            raise ValueError(f'No sources in {name}')
        for file in files:
            if file.is_file():
                bundled = root/'cvm'/file.relative_to(root/name)
                if file.read_bytes() != bundled.read_bytes():
                    raise ValueError(f'Bundled copy differs from {file}')


def test(root, prefix):
    base = root/'cvm'
    build = base/'build'
    run('cmake', '-S', base, '-B', build, '-DBUILD_TESTING=ON', '-DCMAKE_BUILD_TYPE=Release')
    run('cmake', '--build', build, '--target', 'test-binaries', '-j4')
    run('ctest', '--test-dir', build, '-j4', '--output-on-failure')
    run('cmake', '--install', build, '--prefix', prefix)
    tools = prefix/'bin'
    for name in ('cvm-c', 'cvm-basic'):
        client = root/name/'build'
        run('cmake', '-S', root/name, '-B', client, f'-DCVM_SDK={prefix}')
        run('cmake', '--build', client, '-j4')
        run('ctest', '--test-dir', client, '--output-on-failure')
    run(sys.executable, root/'cvm-studio/src/cvmstudio.py', '--sdk', prefix, '--self-test')
    for name in ('cvm-examples', 'cvm-boards', 'cvm-devices'):
        run(sys.executable, root/name/'check.py', tools)
        for manifest in sorted((root/name).glob('*/package.json')):
            key = manifest.parent.name
            pack = [sys.executable, tools/'cvmpack', '--store', root/'store']
            run(*pack, 'install', manifest.parent)
            project = root/'working copies'/key
            run(*pack, 'new', key, project)
            run(sys.executable, tools/'cvmlab', 'run', project/'project.json')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local', type=Path, help='parent of offline Git repositories')
    parser.add_argument('--install', type=Path, help='retain a fresh SDK installation')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        prefix = args.install.absolute() if args.install else root/'Installed SDK'
        if prefix.exists() or prefix.is_symlink():
            parser.error('Choose a new installation directory')
        checkout(root, args.local.resolve() if args.local else None)
        compare(root)
        test(root, prefix)
    print('SDK qualification passed')


if __name__ == '__main__':
    main()
